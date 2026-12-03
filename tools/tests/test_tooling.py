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

    # Cases below were checked against a real YAML parser (Ruby Psych) during the 2026-11-29
    # foundation verification: each is either a YAML syntax error or a non-string value.
    def test_rejects_plain_values_yaml_cannot_parse(self):
        for v in ("`code` first", "@mention", "%percent", "- dash", "? question", "#hash", "ends with:"):
            with self.subTest(v=v):
                fm = frontmatter.parse(f"---\nname: x\ndescription: {v}\n---\n")
                self.assertTrue(any("quote the value" in e for e in fm.errors), fm.errors)

    def test_rejects_plain_values_yaml_reads_as_non_strings(self):
        for v in ("true", "yes", "on", "No", "null", "~", "1.0", "1e3", "-12", ".inf", "2026-11-29", "1:20"):
            with self.subTest(v=v):
                fm = frontmatter.parse(f"---\nname: x\ndescription: d\nmetadata:\n  k: {v}\n---\n")
                self.assertTrue(any("not a string" in e for e in fm.errors), fm.errors)
                quoted = frontmatter.parse(f'---\nname: x\ndescription: d\nmetadata:\n  k: "{v}"\n---\n')
                self.assertEqual(quoted.errors, [])
                self.assertEqual(quoted.fields["metadata"]["k"], v)

    def test_accepts_plain_strings_yaml_reads_as_strings(self):
        for v in ("0.1.0", "-foo bar", "a:b", "a #comment", "use [x] or {y}", "see https://example.org now"):
            with self.subTest(v=v):
                fm = frontmatter.parse(f"---\nname: x\ndescription: {v}\n---\n")
                self.assertEqual(fm.errors, [])

    def test_empty_metadata_map_rejected(self):
        fm = frontmatter.parse("---\nname: x\ndescription: d\nmetadata:\n---\n")
        self.assertTrue(any("no nested keys" in e for e in fm.errors))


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

    def test_repository_schemas_are_well_formed(self):
        for p in sorted(repo.SCHEMAS.glob("*.json")):
            with self.subTest(schema=p.name):
                self.assertEqual(schema.check_schema(repo.load_json(p)), [])

    def test_check_schema_finds_unreached_defects(self):
        bad = {"type": "object", "properties": {
            "a": {"type": "string", "pattern": "([unclosed"},
            "b": {"$ref": "#/$defs/missing"},
            "c": {"type": "strng"},
            "d": {"enum": []},
            "e": {"oneOf": []}}}
        joined = " ".join(schema.check_schema(bad))
        for needle in ("invalid regular expression", "does not resolve", "unknown type", "non-empty list", "unsupported"):
            self.assertIn(needle, joined)
        # A dangling $ref reached by an instance is a SchemaError, not a KeyError crash.
        with self.assertRaises(schema.SchemaError):
            schema.validate("x", {"$ref": "#/$defs/missing"})

    def test_evaluation_templates_match_schemas(self):
        tpl = repo.ROOT / "templates" / "evaluation-template"
        for name, sch in (("activation", "eval-activation"), ("correctness", "eval-correctness"), ("result", "eval-result")):
            with self.subTest(template=name):
                errs = schema.validate(repo.load_json(tpl / f"{name}.json"), repo.load_json(repo.SCHEMAS / f"{sch}.schema.json"))
                self.assertEqual(errs, [])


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

    def test_non_utf8_skill_reported_not_crash(self):
        with TempDir() as t:
            d = make_skill(t)
            (d / "SKILL.md").write_bytes(b"---\nname: sample-skill\n\xff\xfe\n---\n")
            self.assertIn("files.encoding", codes(self.run_skill(d)))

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


@unittest.skipUnless(shutil.which("git"), "git not available")
class DcoTests(unittest.TestCase):
    def test_signed_unsigned_and_mismatched_commits(self):
        import subprocess
        import check_dco
        with TempDir() as t:
            def git(*a):
                return subprocess.run(["git", "-c", "user.name=A", "-c", "user.email=a@example.org", "-c", "commit.gpgsign=false", *a],
                                      cwd=t, check=True, capture_output=True, text=True).stdout.strip()
            git("init", "-q")
            git("commit", "-q", "--allow-empty", "-m", "base")
            base = git("rev-parse", "HEAD")
            git("commit", "-q", "--allow-empty", "-s", "-m", "signed")
            signed = git("rev-parse", "HEAD")
            self.assertEqual(check_dco.unsigned_commits(base, signed, cwd=t), (1, []))
            git("commit", "-q", "--allow-empty", "-m", "unsigned")
            git("commit", "-q", "--allow-empty", "-m", "wrong signer\n\nSigned-off-by: B <b@example.org>")
            checked, bad = check_dco.unsigned_commits(base, "HEAD", cwd=t)
            self.assertEqual(checked, 3)
            self.assertEqual(len(bad), 2)


class RepositoryTests(unittest.TestCase):
    """Run whole-repository validation against a temporary copy so mutations are isolated."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()) / "repo"
        shutil.copytree(repo.ROOT, self.tmp, ignore=shutil.ignore_patterns(".git", "__pycache__", ".DS_Store"))
        self.saved = {k: getattr(repo, k) for k in ("ROOT", "SKILLS", "REGISTRY", "SCHEMAS", "EVALS", "STATE", "CATALOG_DOC", "ROADMAP_DOC", "README_DOC")}
        repo.ROOT = self.tmp
        repo.SKILLS = self.tmp / "skills"
        repo.REGISTRY = self.tmp / "registry"
        repo.SCHEMAS = self.tmp / "registry" / "schemas"
        repo.EVALS = self.tmp / "evals"
        repo.STATE = self.tmp / "project" / "state.json"
        repo.CATALOG_DOC = self.tmp / "docs" / "specifications" / "SKILL-CATALOG.md"
        repo.ROADMAP_DOC = self.tmp / "docs" / "specifications" / "IMPLEMENTATION-ROADMAP.md"
        repo.README_DOC = self.tmp / "README.md"

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(repo, k, v)
        shutil.rmtree(self.tmp.parent)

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
        rm = repo.README_DOC
        rm.write_text(repo.replace_generated(rm.read_text(), "skills", render.render_readme_skills(cat)))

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
        def f(d):  # a status claim with no collection-level record behind it
            d["records"] = [r for r in d["records"] if r["client"] != d["clients"][0]["id"]]
            d["clients"][0]["status"] = "VERIFIED"
        self.edit_json("registry/compatibility.json", f)
        self.regenerate()
        self.assertIn("compat.evidence", codes(self.run_repo()))

    def test_secret_pattern_detected(self):
        fake = "AKIA" + "ABCDEFGHIJKLMNOP"
        (self.tmp / "docs" / "leak.md").write_text(f"key {fake}\n", encoding="utf-8")
        self.assertIn("security.secrets", codes(self.run_repo()))

    def test_broken_doc_link(self):
        (self.tmp / "docs" / "broken.md").write_text("[x](./does-not-exist.md)\n", encoding="utf-8")
        self.assertIn("docs.links", codes(self.run_repo()))

    def edit_state(self, fn):
        self.edit_json("project/state.json", fn)
        self.regenerate()
        return self.run_repo()

    def test_milestone_done_with_open_gate(self):
        def f(d):
            m = d["milestones"][0]
            m["status"] = "DONE"
            for c in m["exit_criteria"]:
                c["state"], c["evidence"] = "PASS", c["evidence"] or ["README.md"]
            m["gates"]["open-gate"] = {"state": "PENDING", "justification": "test"}
        rep = self.edit_state(f)
        self.assertTrue(any("gates are unresolved" in x.message for x in rep.findings), [x.message for x in rep.findings])

    def test_current_milestone_must_be_earliest_incomplete(self):
        def later(d):
            ms = d["milestones"]
            first_open = next(i for i, m in enumerate(ms) if m["status"] not in ("DONE", "VERIFIED", "NOT_APPLICABLE"))
            # Any other milestone violates the rule; pick a later one if it exists, else an earlier one (the first open
            # milestone can be the last defined one, as after the v0.9.0 release).
            other = first_open + 1 if first_open + 1 < len(ms) else first_open - 1
            d["current_milestone"] = ms[other]["id"]
        rep = self.edit_state(later)
        self.assertTrue(any("earliest incomplete milestone" in x.message for x in rep.findings))

    def test_missing_evidence_path(self):
        rep = self.edit_state(lambda d: d["tasks"][0]["evidence"].append("docs/does-not-exist.md#x"))
        self.assertTrue(any("does-not-exist.md" in x.message for x in rep.findings))

    def test_experimental_pack_honours_declared_floor(self):
        def f(d):
            d["packs"].append({"id": "exp", "name": "Experimental", "description": "Experimental test pack.", "audience": "testers",
                               "maturity_floor": "L2", "experimental": True, "skills": ["debugging"], "recommended": []})
        self.edit_json("registry/packs.json", f)
        self.regenerate()
        self.assertIn("packs.maturity", codes(self.run_repo()))

    def test_l2_requires_typed_pass_evidence(self):
        def f(d):
            s = next(s for s in d["skills"] if s["id"] == "debugging")
            # Keep only one functional PASS so the rule must fire regardless of later evidence.
            functional = [e for e in s["evaluation"]["evidence"] if "-functional-" in e]
            s["evaluation"]["evidence"] = [e for e in s["evaluation"]["evidence"] if "-functional-" not in e] + functional[:1]
            s["maturity"] = "L2"
        self.edit_json("registry/catalog.json", f)
        self.regenerate()
        rep = self.run_repo()
        self.assertTrue(any("'functional' result(s), found 1" in x.message for x in rep.findings), [x.message for x in rep.findings])

    def test_l2_accepted_with_full_evidence_set(self):
        # Necessary-condition check only (EVALUATION-STANDARD §9): debugging's recorded evidence satisfies it.
        self.edit_json("registry/catalog.json", lambda d: next(s for s in d["skills"] if s["id"] == "debugging").update(maturity="L2"))
        self.regenerate()
        self.assertFalse(any("'functional' result(s)" in x.message or "'safety' result(s)" in x.message for x in self.run_repo().findings))

    def test_l3_requires_verified_client_record(self):
        self.edit_json("registry/catalog.json", lambda d: next(s for s in d["skills"] if s["id"] == "debugging").update(maturity="L3"))
        self.edit_json("registry/compatibility.json", lambda d: d.update(records=[r for r in d["records"] if r["scope"] != "debugging"]))
        self.regenerate()
        self.assertTrue(any("VERIFIED in-client" in x.message for x in self.run_repo().findings))

    def test_invalid_schema_file_reported(self):
        self.edit_json("registry/schemas/packs.schema.json", lambda d: d["properties"]["packs"]["items"]["properties"]["id"].update(pattern="([x"))
        self.assertIn("registry.schema", codes(self.run_repo()))

    def test_activation_needs_keyword_overlap_negative(self):
        self.edit_json("evals/activation/debugging.json", lambda d: d.update(negative=[n for n in d["negative"] if n["kind"] != "keyword-overlap"]))
        self.assertIn("evals.activation", codes(self.run_repo()))

    def test_fixtureless_scenario_needs_context(self):
        def drop(d):
            s = next(x for x in d["scenarios"] if x["fixture"] == "none")
            s.pop("context", None)
        self.edit_json("evals/correctness/debugging.json", drop)
        self.assertTrue(any("requires 'context'" in x.message for x in self.run_repo().findings))

    def test_done_when_must_require_reporting_embedded_instructions(self):
        md = self.tmp / "skills" / "debugging" / "SKILL.md"
        text = md.read_text(encoding="utf-8")
        head, rest = text.split("## Done when", 1)
        body, tail = rest.split("\n## ", 1)
        body = "\n".join(l for l in body.splitlines() if "instruction" not in l.lower())
        md.write_text(head + "## Done when" + body + "\n## " + tail, encoding="utf-8")
        self.assertIn("skill.done-when", codes(self.run_repo()))

    def test_unregistered_skill_directory(self):
        make_skill(self.tmp / "skills", name="sample-skill")
        self.assertIn("skill.registry", codes(self.run_repo()))


if __name__ == "__main__":
    unittest.main()
