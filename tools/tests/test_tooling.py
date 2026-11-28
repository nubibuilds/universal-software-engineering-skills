"""Tests for USES repository tooling. Run: python3 -m unittest discover -s tools/tests -v"""
from __future__ import annotations

import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS / "lib"))
sys.path.insert(0, str(TOOLS / "validator"))

from usestools import frontmatter, render, repo, schema  # noqa: E402
import validate  # noqa: E402

GOOD_SKILL = """---
name: sample-skill
description: Does a sample thing for testing the validator in a reasonably descriptive way so the description length stays inside the USES target range of characters. Use when testing the USES validator against a known-good skill directory. Not for real engineering work.
license: Apache-2.0
metadata:
  version: "0.1.0"
  category: quality-engineering
  scope: technology-agnostic
---

# Sample Skill

## When to use
Testing.

## Workflow
1. Read `references/detail.md` when you need detail.

## Done when
- Tests pass.
"""


def codes(rep):
    return {f.code for f in rep.findings if f.level == "error"}


class TempDir:
    def __enter__(self):
        self.path = Path(tempfile.mkdtemp())
        return self.path

    def __exit__(self, *exc):
        shutil.rmtree(self.path)


def make_skill(root: Path, name="sample-skill", text=GOOD_SKILL, refs=True) -> Path:
    d = root / name
    (d / "references").mkdir(parents=True)
    (d / "SKILL.md").write_text(text, encoding="utf-8")
    if refs:
        (d / "references" / "detail.md").write_text("# Detail\n", encoding="utf-8")
    return d


class FrontmatterTests(unittest.TestCase):
    def test_parses_subset(self):
        fm = frontmatter.parse(GOOD_SKILL)
        self.assertEqual(fm.errors, [])
        self.assertEqual(fm.fields["name"], "sample-skill")
        self.assertEqual(fm.fields["metadata"]["version"], "0.1.0")
        self.assertTrue(fm.body.lstrip().startswith("# Sample Skill"))

    def test_rejects_block_scalar(self):
        fm = frontmatter.parse("---\nname: x\ndescription: >\n  folded\n---\n")
        self.assertTrue(any("block scalars" in e or "unexpected indentation" in e for e in fm.errors))

    def test_rejects_flow_collection(self):
        fm = frontmatter.parse("---\nname: x\ndescription: [a, b]\n---\n")
        self.assertTrue(any("flow collections" in e for e in fm.errors))

    def test_rejects_missing_delimiters(self):
        self.assertTrue(frontmatter.parse("name: x\n").errors)
        self.assertTrue(frontmatter.parse("---\nname: x\n").errors)

    def test_duplicate_key(self):
        fm = frontmatter.parse("---\nname: a\nname: b\n---\n")
        self.assertTrue(any("duplicate" in e for e in fm.errors))

    def test_quoted_values_and_escapes(self):
        fm = frontmatter.parse('---\nname: "a"\ndescription: \'it\'\'s: fine\'\nlicense: "say \\"hi\\""\n---\n')
        self.assertEqual(fm.errors, [])
        self.assertEqual(fm.fields["description"], "it's: fine")
        self.assertEqual(fm.fields["license"], 'say "hi"')

    def test_plain_value_with_colon_space_rejected(self):
        fm = frontmatter.parse("---\nname: x\ndescription: Use when: something\n---\n")
        self.assertTrue(any("quote the value" in e for e in fm.errors))


class SchemaTests(unittest.TestCase):
    def test_required_and_types(self):
        s = {"type": "object", "required": ["a"], "properties": {"a": {"type": "integer"}}, "additionalProperties": False}
        self.assertEqual(schema.validate({"a": 1}, s), [])
        self.assertTrue(schema.validate({}, s))
        self.assertTrue(schema.validate({"a": "x"}, s))
        self.assertTrue(schema.validate({"a": 1, "b": 2}, s))

    def test_if_then_and_ref(self):
        s = {"$defs": {"n": {"type": "string", "pattern": "^x"}},
             "if": {"properties": {"k": {"const": "a"}}}, "then": {"required": ["v"], "properties": {"v": {"$ref": "#/$defs/n"}}}}
        self.assertEqual(schema.validate({"k": "b"}, s), [])
        self.assertTrue(schema.validate({"k": "a"}, s))
        self.assertTrue(schema.validate({"k": "a", "v": "y"}, s))
        self.assertEqual(schema.validate({"k": "a", "v": "xy"}, s), [])

    def test_unsupported_keyword_raises(self):
        with self.assertRaises(schema.SchemaError):
            schema.validate({}, {"oneOf": []})

    def test_repository_schemas_use_supported_keywords(self):
        for p in sorted(repo.SCHEMAS.glob("*.json")):
            schema.validate({}, repo.load_json(p))  # raises SchemaError on unsupported keywords


class SkillValidationTests(unittest.TestCase):
    def run_skill(self, d):
        rep = validate.Report()
        validate.validate_skill(d, rep)
        return rep

    def test_good_skill_passes(self):
        with TempDir() as t:
            rep = self.run_skill(make_skill(t))
            self.assertEqual(rep.errors, 0, [f.message for f in rep.findings])

    def test_name_must_match_directory(self):
        with TempDir() as t:
            d = make_skill(t, name="other-name")
            self.assertIn("skill.name", codes(self.run_skill(d)))

    def test_invalid_names(self):
        for bad in ("Sample", "-sample", "sample-", "sam--ple", "a" * 65):
            with self.subTest(bad=bad), TempDir() as t:
                d = make_skill(t, name=bad, text=GOOD_SKILL.replace("name: sample-skill", f"name: {bad}"))
                self.assertIn("skill.name", codes(self.run_skill(d)))

    def test_description_limits(self):
        with TempDir() as t:
            d = make_skill(t, text=GOOD_SKILL.replace("description: Does", "description: " + "x" * 1030 + " Does"))
            self.assertIn("skill.description", codes(self.run_skill(d)))
        with TempDir() as t:
            text = "\n".join(l for l in GOOD_SKILL.split("\n") if not l.startswith("description:"))
            self.assertIn("skill.description", codes(self.run_skill(make_skill(t, text=text))))

    def test_unknown_field_and_allowed_tools(self):
        with TempDir() as t:
            d = make_skill(t, text=GOOD_SKILL.replace("license: Apache-2.0", "license: Apache-2.0\nversion: 1\nallowed-tools: Read"))
            c = codes(self.run_skill(d))
            self.assertIn("skill.frontmatter", c)
            self.assertIn("skill.allowed-tools", c)

    def test_missing_reference_and_unreferenced_file(self):
        with TempDir() as t:
            d = make_skill(t, refs=False)
            self.assertIn("skill.links", codes(self.run_skill(d)))
        with TempDir() as t:
            d = make_skill(t)
            (d / "references" / "orphan.md").write_text("x", encoding="utf-8")
            self.assertIn("skill.unreferenced", codes(self.run_skill(d)))

    def test_reference_inside_command_counts(self):
        with TempDir() as t:
            d = make_skill(t, text=GOOD_SKILL + "\nRun `python3 scripts/check.py <dir> --json` when needed.\n")
            (d / "scripts").mkdir()
            (d / "scripts" / "check.py").write_text("print(1)\n", encoding="utf-8")
            rep = self.run_skill(d)
            self.assertNotIn("skill.unreferenced", codes(rep), [f.message for f in rep.findings])

    def test_link_outside_skill_rejected(self):
        with TempDir() as t:
            d = make_skill(t, text=GOOD_SKILL + "\nSee [x](../other/SKILL.md).\n")
            (t / "other").mkdir()
            (t / "other" / "SKILL.md").write_text("x", encoding="utf-8")
            self.assertIn("skill.links", codes(self.run_skill(d)))

    def test_empty_directory_rejected(self):
        with TempDir() as t:
            d = make_skill(t)
            (d / "scripts").mkdir()
            self.assertIn("skill.structure", codes(self.run_skill(d)))

    def test_line_limit(self):
        with TempDir() as t:
            d = make_skill(t, text=GOOD_SKILL + "line\n" * 501)
            self.assertIn("skill.size", codes(self.run_skill(d)))

    def test_skill_template_is_valid_after_rename(self):
        tpl = repo.ROOT / "templates" / "skill-template"
        self.assertTrue((tpl / "SKILL.md").is_file(), "templates/skill-template/SKILL.md missing")
        rep = validate.Report()
        validate.validate_skill(tpl, rep)
        self.assertEqual(rep.errors, 0, [f"{f.code}: {f.message}" for f in rep.findings if f.level == "error"])


class RepositoryTests(unittest.TestCase):
    """Run whole-repository validation against a temporary copy so mutations are isolated."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        for name in ("registry", "skills", "evals", "project", "docs", "governance", "templates"):
            src = repo.ROOT / name
            if src.exists():
                shutil.copytree(src, self.tmp / name)
        self.saved = {k: getattr(repo, k) for k in ("ROOT", "SKILLS", "REGISTRY", "SCHEMAS", "EVALS", "STATE", "CATALOG_DOC", "ROADMAP_DOC")}
        repo.ROOT = self.tmp
        repo.SKILLS = self.tmp / "skills"
        repo.REGISTRY = self.tmp / "registry"
        repo.SCHEMAS = self.tmp / "registry" / "schemas"
        repo.EVALS = self.tmp / "evals"
        repo.STATE = self.tmp / "project" / "state.json"
        repo.CATALOG_DOC = self.tmp / "docs" / "specifications" / "SKILL-CATALOG.md"
        repo.ROADMAP_DOC = self.tmp / "docs" / "specifications" / "IMPLEMENTATION-ROADMAP.md"

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(repo, k, v)
        shutil.rmtree(self.tmp)

    def run_repo(self):
        rep = validate.Report()
        validate.validate_repository(rep)
        return rep

    def edit_json(self, rel, fn):
        p = self.tmp / rel
        data = json.loads(p.read_text(encoding="utf-8"))
        fn(data)
        p.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def regenerate(self):
        cat = repo.load_json(repo.REGISTRY / "catalog.json")
        doc = repo.CATALOG_DOC
        doc.write_text(repo.replace_generated(doc.read_text(), "catalog", render.render_catalog(
            cat, repo.load_json(repo.REGISTRY / "packs.json"), repo.load_json(repo.REGISTRY / "compatibility.json"))))
        st = repo.load_json(repo.STATE)
        rd = repo.ROADMAP_DOC
        rd.write_text(repo.replace_generated(rd.read_text(), "status", render.render_status(st, cat)))

    def test_current_repository_copy_is_valid(self):
        rep = self.run_repo()
        self.assertEqual(rep.errors, 0, [f"{f.code} {f.path}: {f.message}" for f in rep.findings if f.level == "error"])

    def test_duplicate_skill_id(self):
        self.edit_json("registry/catalog.json", lambda d: d["skills"].append(copy.deepcopy(d["skills"][0])))
        self.assertIn("registry.duplicate", codes(self.run_repo()))

    def test_merge_chain_detected(self):
        def f(d):
            merged = [s for s in d["skills"] if s["status"] == "merged"]
            merged[0]["merged_into"] = merged[1]["id"]
        self.edit_json("registry/catalog.json", f)
        self.assertIn("registry.cycles", codes(self.run_repo()))

    def test_maturity_requires_evidence(self):
        def f(d):
            s = next(x for x in d["skills"] if x["status"] == "canonical" and x["implementation"] == "planned")
            s["maturity"] = "L2"
        self.edit_json("registry/catalog.json", f)
        self.assertIn("registry.maturity", codes(self.run_repo()))

    def test_stale_generated_doc(self):
        self.edit_json("registry/catalog.json", lambda d: d["skills"][0].update(description="A changed description that the generated table renders."))
        self.assertIn("docs.generated", codes(self.run_repo()))

    def test_state_done_without_evidence(self):
        def f(d):
            d["tasks"][0]["evidence"] = []
            d["tasks"][0]["state"] = "DONE"
        self.edit_json("project/state.json", f)
        self.regenerate()
        self.assertIn("state.evidence", codes(self.run_repo()))

    def test_state_dependency_cycle(self):
        def f(d):
            d["tasks"][0]["depends_on"] = [d["tasks"][1]["id"]]
            d["tasks"][1]["depends_on"] = [d["tasks"][0]["id"]]
            d["tasks"][0]["state"] = d["tasks"][1]["state"] = "PLANNED"
        self.edit_json("project/state.json", f)
        self.regenerate()
        self.assertIn("state.cycles", codes(self.run_repo()))

    def test_pack_rules(self):
        def f(d):
            d["packs"].append({"id": "complete", "name": "Complete", "description": "All stable skills.", "audience": "everyone",
                               "maturity_floor": "L1", "experimental": True, "skills": ["not-a-skill"], "recommended": []})
        self.edit_json("registry/packs.json", f)
        self.regenerate()
        c = codes(self.run_repo())
        self.assertIn("packs.refs", c)
        self.assertIn("packs.maturity", c)

    def test_compat_claim_without_record(self):
        self.edit_json("registry/compatibility.json", lambda d: d["clients"][0].update(status="VERIFIED"))
        self.regenerate()
        self.assertIn("compat.evidence", codes(self.run_repo()))

    def test_secret_pattern_detected(self):
        fake = "AKIA" + "ABCDEFGHIJKLMNOP"
        (self.tmp / "docs" / "leak.md").write_text(f"key {fake}\n", encoding="utf-8")
        self.assertIn("security.secrets", codes(self.run_repo()))

    def test_broken_doc_link(self):
        (self.tmp / "docs" / "broken.md").write_text("[x](./does-not-exist.md)\n", encoding="utf-8")
        self.assertIn("docs.links", codes(self.run_repo()))

    def test_unregistered_skill_directory(self):
        make_skill(self.tmp / "skills", name="sample-skill")
        self.assertIn("skill.registry", codes(self.run_repo()))


if __name__ == "__main__":
    unittest.main()
