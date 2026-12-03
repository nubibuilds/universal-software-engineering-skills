#!/usr/bin/env python3
"""USES repository validator.

Usage:
    python3 tools/validator/validate.py              # validate the whole repository
    python3 tools/validator/validate.py --json       # machine-readable findings
    python3 tools/validator/validate.py --skill PATH # validate one skill directory only (no registry checks)

Exit status: 0 when there are no errors (warnings allowed), 1 when any error is found, 2 on usage error.
Requires Python >= 3.10 and no third-party packages.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from usestools import frontmatter, render, repo, schema  # noqa: E402

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
REQUIRED_SECTIONS = ["When to use", "Workflow", "Done when"]
MAX_LINES = 500
BODY_CHAR_WARN = 20000
DESC_TARGET = (250, 600)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
CODE_PATH_RE = re.compile(r"(?<![\w/.-])((?:references|scripts|assets|examples)/[\w./-]*[\w])")
SECRET_PATTERNS = [
    ("private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("AWS access key id", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b")),
    ("Anthropic/OpenAI style API key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{32,}\b")),
]
L2_RESULT_TYPES = {"activation": 1, "functional": 2, "safety": 1, "baseline": 1}  # EVALUATION-STANDARD.md §9
# A leading repository path in an evidence string: 'dir/file.ext', 'dir/sub', or a top-level '*.md|json|yml'.
EVIDENCE_PATH_RE = re.compile(r"^((?:[A-Za-z0-9_.-]+/)+(?:[A-Za-z0-9_.-]*[A-Za-z0-9_-])?|[A-Za-z0-9_.-]+\.(?:md|json|ya?ml|py))(?=$|[\s#:,;(*<{])")
TEXT_SUFFIXES = {".md", ".json", ".py", ".yml", ".yaml", ".txt", ".sh", ".js", ".ts", ".go", ".rs", ".toml", ".cfg", ".ini", ""}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}


@dataclass
class Finding:
    level: str  # "error" | "warning"
    code: str
    path: str
    message: str


class Report:
    def __init__(self) -> None:
        self.findings: list[Finding] = []

    def error(self, code: str, path, message: str) -> None:
        self.findings.append(Finding("error", code, _rel(path), message))

    def warn(self, code: str, path, message: str) -> None:
        self.findings.append(Finding("warning", code, _rel(path), message))

    @property
    def errors(self) -> int:
        return sum(1 for f in self.findings if f.level == "error")

    @property
    def warnings(self) -> int:
        return sum(1 for f in self.findings if f.level == "warning")


def _rel(path) -> str:
    try:
        return str(Path(path).resolve().relative_to(repo.ROOT))
    except (ValueError, OSError):
        return str(path)


# --------------------------------------------------------------------------- skills

def validate_skill(skill_dir: Path, rep: Report, registry_entry: dict | None = None) -> dict | None:
    """Validate one skill directory. Returns parsed frontmatter fields or None."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        rep.error("skill.structure", skill_dir, "missing SKILL.md")
        return None
    text = _read_text(skill_md, rep)
    if text is None:
        return None
    fm = frontmatter.parse(text)
    for e in fm.errors:
        rep.error("skill.frontmatter", skill_md, e)
    if fm.errors and not fm.fields:
        return None
    f = fm.fields

    unknown = set(f) - SPEC_FIELDS
    for k in sorted(unknown):
        rep.error("skill.frontmatter", skill_md, f"field '{k}' is not defined by the Agent Skills specification")

    # name (SPEC)
    name = f.get("name")
    if not name:
        rep.error("skill.name", skill_md, "required field 'name' is missing")
    else:
        if not (1 <= len(name) <= 64):
            rep.error("skill.name", skill_md, f"name must be 1-64 characters (got {len(name)})")
        if not NAME_RE.match(name):
            rep.error("skill.name", skill_md, "name may contain only a-z, 0-9 and single hyphens, and must not start or end with a hyphen")
        if name != skill_dir.name:
            rep.error("skill.name", skill_md, f"name '{name}' must match directory name '{skill_dir.name}'")

    # description (SPEC + USES target)
    desc = f.get("description")
    if not desc:
        rep.error("skill.description", skill_md, "required field 'description' is missing or empty")
    else:
        if len(desc) > 1024:
            rep.error("skill.description", skill_md, f"description exceeds 1024 characters ({len(desc)})")
        elif not (DESC_TARGET[0] <= len(desc) <= DESC_TARGET[1]):
            rep.warn("skill.description", skill_md, f"description is {len(desc)} characters; USES target is {DESC_TARGET[0]}-{DESC_TARGET[1]}")
        if not re.search(r"\bUse (?:when|for|to)\b", desc):
            rep.warn("skill.description", skill_md, "description should state when to use the skill (e.g. 'Use when ...')")

    # optional SPEC fields + USES conventions
    if "compatibility" in f and not (1 <= len(f["compatibility"]) <= 500):
        rep.error("skill.compatibility", skill_md, "compatibility must be 1-500 characters")
    if f.get("license") != "Apache-2.0":
        rep.error("skill.license", skill_md, "USES skills must declare 'license: Apache-2.0'")
    if "allowed-tools" in f:
        rep.error("skill.allowed-tools", skill_md, "'allowed-tools' is experimental and client-specific; USES core skills must not set it (put it in an adapter)")
    meta = f.get("metadata")
    if not isinstance(meta, dict):
        rep.error("skill.metadata", skill_md, "USES skills must include a 'metadata' map with version, category and scope")
        meta = {}
    else:
        for k in ("version", "category", "scope"):
            if k not in meta:
                rep.error("skill.metadata", skill_md, f"metadata.{k} is required by the USES authoring standard")
        if "version" in meta and not SEMVER_RE.match(meta["version"]):
            rep.error("skill.metadata", skill_md, f"metadata.version '{meta['version']}' is not MAJOR.MINOR.PATCH")
        if meta.get("scope") not in (None, "technology-agnostic", "specialist"):
            rep.error("skill.metadata", skill_md, "metadata.scope must be 'technology-agnostic' or 'specialist'")

    # size (SPEC recommendation; USES enforces the line limit)
    n_lines = text.count("\n") + (0 if text.endswith("\n") else 1)
    if n_lines > MAX_LINES:
        rep.error("skill.size", skill_md, f"SKILL.md has {n_lines} lines; limit is {MAX_LINES}")
    if len(fm.body) > BODY_CHAR_WARN:
        rep.warn("skill.size", skill_md, f"body is {len(fm.body)} characters (~{len(fm.body)//4} tokens); recommended < ~5000 tokens")

    # sections (engineering gate, partly automated)
    headings = {m.group(1).strip() for m in re.finditer(r"^##\s+(.+)$", fm.body, re.M)}
    for sec in REQUIRED_SECTIONS:
        if sec not in headings:
            rep.warn("skill.sections", skill_md, f"recommended section '## {sec}' not found")

    # Pilot finding (SKILL-AUTHORING-STANDARD §7): a safety rule about embedded instructions that is not
    # repeated as a completion criterion gets dropped by executors, so "Done when" must carry it too.
    sections = _sections(fm.body)
    safety, done = sections.get("Safety", ""), sections.get("Done when", "")
    if re.search(r"embedded instruction|instructions? (embedded|aimed at)", safety, re.I) and not re.search(r"embedded instruction|instructions? aimed at|instruction", done, re.I):
        rep.error("skill.done-when", skill_md, "'## Safety' covers embedded instructions but '## Done when' does not require reporting them (SKILL-AUTHORING-STANDARD §7)")

    # v0.2.0 finding: executors installed packages or started containers to "verify" work when Safety was silent.
    if safety and not re.search(r"\binstall", safety, re.I):
        rep.warn("skill.safety-install", skill_md, "'## Safety' does not say that installing packages or tools, downloads, or starting containers needs approval")

    # links and references
    _check_skill_links(skill_dir, text, rep)

    # registry consistency
    if registry_entry is not None:
        if registry_entry.get("version") != meta.get("version"):
            rep.error("skill.registry", skill_md, f"metadata.version '{meta.get('version')}' != registry version '{registry_entry.get('version')}'")
        if meta.get("category") and meta["category"] != registry_entry.get("domain"):
            rep.error("skill.registry", skill_md, f"metadata.category '{meta['category']}' != registry domain '{registry_entry.get('domain')}'")
        if meta.get("scope") and meta["scope"] != registry_entry["applicability"]["scope"]:
            rep.error("skill.registry", skill_md, "metadata.scope differs from registry applicability.scope")
    return f


def _sections(body: str) -> dict:
    """Map each '## Heading' to its text, up to the next '## ' heading."""
    out, cur = {}, None
    for line in body.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            cur = m.group(1)
            out[cur] = ""
        elif cur is not None:
            out[cur] += line + "\n"
    return out


def _check_skill_links(skill_dir: Path, text: str, rep: Report) -> None:
    skill_md = skill_dir / "SKILL.md"
    root = skill_dir.resolve()
    targets = set()
    for m in LINK_RE.finditer(text):
        targets.add(m.group(1))
    for m in CODE_PATH_RE.finditer(text):
        targets.add(m.group(1))
    referenced = set()
    for t in sorted(targets):
        if re.match(r"^[a-z]+:", t) or t.startswith("#"):
            continue
        t_path = t.split("#", 1)[0]
        if t_path.startswith("/"):
            rep.error("skill.links", skill_md, f"absolute path '{t}' is not portable; use a path relative to the skill root")
            continue
        resolved = (skill_dir / t_path).resolve()
        if root not in resolved.parents and resolved != root:
            rep.error("skill.links", skill_md, f"'{t}' points outside the skill directory; skills must be standalone")
            continue
        if not resolved.exists():
            rep.error("skill.links", skill_md, f"referenced file '{t}' does not exist")
            continue
        if len(Path(t_path).parts) > 2:
            rep.warn("skill.links", skill_md, f"'{t}' is nested more than one level deep")
        referenced.add(resolved)
    for p in sorted(skill_dir.rglob("*")):
        if p.is_dir() or p.name == "SKILL.md" or p.name == ".DS_Store" or "__pycache__" in p.parts:
            continue
        if p.resolve() not in referenced:
            rep.error("skill.unreferenced", p, "file is not referenced from SKILL.md; reference it with when to read/run it, or remove it")
    for d in sorted(x for x in skill_dir.rglob("*") if x.is_dir()):
        if d.name != "__pycache__" and not any(c.name != ".DS_Store" for c in d.iterdir()):
            rep.error("skill.structure", d, "empty directory; create optional directories only when they hold content")
    # reference files: one level deep (no links onward to other references) and TOC when long
    for ref in sorted((skill_dir / "references").glob("*.md")) if (skill_dir / "references").is_dir() else []:
        rtext = _read_text(ref, rep)
        if rtext is None:
            continue
        if rtext.count("\n") > 100 and not re.search(r"^##\s+Contents", rtext, re.M):
            rep.warn("skill.references", ref, "reference longer than 100 lines should start with a '## Contents' section")
        for m in LINK_RE.finditer(rtext):
            t = m.group(1)
            if not re.match(r"^[a-z]+:", t) and not t.startswith("#") and t.endswith(".md"):
                rep.warn("skill.references", ref, f"reference links to another file '{t}'; keep references one level deep")


# --------------------------------------------------------------------------- registry

def _schema_check(data, schema_name: str, path: Path, rep: Report) -> bool:
    try:
        errs = schema.validate(data, repo.load_json(repo.SCHEMAS / schema_name))
    except schema.SchemaError as e:
        rep.error("registry.schema", repo.SCHEMAS / schema_name, str(e))
        return False
    for e in errs:
        rep.error("registry.schema", path, e)
    return not errs


def _load(path: Path, rep: Report):
    try:
        return repo.load_json(path)
    except FileNotFoundError:
        rep.error("registry.missing", path, "required file not found")
    except json.JSONDecodeError as e:
        rep.error("registry.json", path, f"invalid JSON: {e}")
    except UnicodeDecodeError:
        rep.error("registry.json", path, "file is not valid UTF-8")
    return None


def _read_text(path: Path, rep: Report) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        rep.error("files.encoding", path, "file is not valid UTF-8")
        return None


def validate_repository(rep: Report) -> None:
    catalog_path = repo.REGISTRY / "catalog.json"
    packs_path = repo.REGISTRY / "packs.json"
    compat_path = repo.REGISTRY / "compatibility.json"
    catalog = _load(catalog_path, rep)
    packs = _load(packs_path, rep)
    compat = _load(compat_path, rep)
    state = _load(repo.STATE, rep)
    schemas_ok = True
    for p in sorted(repo.SCHEMAS.glob("*.json")):
        sch = _load(p, rep)
        if sch is None:
            return
        for e in schema.check_schema(sch):
            rep.error("registry.schema", p, f"invalid schema: {e}")
            schemas_ok = False
    if not schemas_ok:
        return  # instance validation against a broken schema is meaningless

    if catalog is None:
        return
    cat_ok = _schema_check(catalog, "catalog.schema.json", catalog_path, rep)
    entries = {}
    for s in catalog.get("skills", []):
        if s.get("id") in entries:
            rep.error("registry.duplicate", catalog_path, f"duplicate skill id '{s.get('id')}'")
        entries[s.get("id")] = s
    if not cat_ok:
        return
    domains = {d["id"] for d in catalog["domains"]}
    canonical = {k: v for k, v in entries.items() if v["status"] == "canonical"}
    results = _load_results(rep)

    for sid, s in entries.items():
        if s["domain"] not in domains:
            rep.error("registry.refs", catalog_path, f"{sid}: unknown domain '{s['domain']}'")
        if s["status"] == "merged":
            tgt = entries.get(s["merged_into"])
            if tgt is None:
                rep.error("registry.refs", catalog_path, f"{sid}: merged_into '{s['merged_into']}' does not exist")
            elif tgt["status"] != "canonical":
                rep.error("registry.cycles", catalog_path, f"{sid}: merged_into '{s['merged_into']}' is not canonical (chained or circular merge)")
        if s["status"] != "canonical":
            if (repo.SKILLS / sid).exists():
                rep.error("registry.refs", repo.SKILLS / sid, f"directory exists for non-canonical entry '{sid}' ({s['status']})")
            continue
        for r in s["related"]:
            if r not in canonical:
                rep.error("registry.refs", catalog_path, f"{sid}: related skill '{r}' is not a canonical entry")
            if r == sid:
                rep.error("registry.refs", catalog_path, f"{sid}: lists itself as related")
        impl, mat, ver = s["implementation"], s["maturity"], s["version"]
        has_dir = (repo.SKILLS / sid / "SKILL.md").is_file()
        if impl == "planned":
            if mat != "none" or ver is not None:
                rep.error("registry.maturity", catalog_path, f"{sid}: planned skills must have maturity 'none' and version null")
            if has_dir:
                rep.error("registry.refs", catalog_path, f"{sid}: skill directory exists but registry says 'planned'")
        else:
            if not has_dir:
                rep.error("registry.refs", catalog_path, f"{sid}: registry says '{impl}' but skills/{sid}/SKILL.md is missing")
            if mat == "none" or ver is None:
                rep.error("registry.maturity", catalog_path, f"{sid}: implemented skills need a maturity (L0+) and a version")
        if repo.maturity_at_least(mat, "L2") and not s["evaluation"]["evidence"]:
            rep.error("registry.maturity", catalog_path, f"{sid}: maturity {mat} requires cited evaluation evidence")
        if repo.maturity_at_least(mat, "L1"):
            for code, f in (("activation", repo.EVALS / "activation" / f"{sid}.json"), ("correctness", repo.EVALS / "correctness" / f"{sid}.json")):
                if not f.is_file():
                    rep.error("registry.maturity", catalog_path, f"{sid}: maturity {mat} requires {code} definitions at {_rel(f)}")
            if not s["limitations"]:
                rep.error("registry.maturity", catalog_path, f"{sid}: maturity {mat} requires documented limitations")
        if repo.maturity_at_least(mat, "L2"):
            # Necessary, not sufficient: thresholds and the edge-scenario requirement stay a reviewer check.
            passed = Counter(results[e]["type"] for e in s["evaluation"]["evidence"] if e in results and results[e]["result"] == "PASS")
            for need, n in L2_RESULT_TYPES.items():
                if passed[need] < n:
                    rep.error("registry.maturity", catalog_path, f"{sid}: maturity {mat} requires at least {n} cited PASS '{need}' result(s), found {passed[need]} (EVALUATION-STANDARD.md §9)")
        for ev in s["evaluation"]["evidence"]:
            if ev not in results:
                rep.error("registry.evidence", catalog_path, f"{sid}: evidence '{ev}' has no record in evals/results/")
            elif results[ev]["skill"] != sid:
                rep.error("registry.evidence", catalog_path, f"{sid}: evidence '{ev}' belongs to skill '{results[ev]['skill']}'")
        if s["evaluation"]["status"] != "NOT_RUN" and not s["evaluation"]["evidence"]:
            rep.error("registry.evidence", catalog_path, f"{sid}: evaluation status {s['evaluation']['status']} requires evidence")

    # skill directories
    if repo.SKILLS.is_dir():
        for d in sorted(p for p in repo.SKILLS.iterdir() if p.is_dir()):
            entry = canonical.get(d.name)
            if entry is None:
                rep.error("skill.registry", d, f"skill directory '{d.name}' has no canonical registry entry")
                validate_skill(d, rep)
            else:
                validate_skill(d, rep, entry)

    if packs is not None and _schema_check(packs, "packs.schema.json", packs_path, rep):
        seen = set()
        for p in packs["packs"]:
            if p["id"] in seen:
                rep.error("packs.duplicate", packs_path, f"duplicate pack id '{p['id']}'")
            seen.add(p["id"])
            for sid in p["skills"] + p["recommended"]:
                s = entries.get(sid)
                if s is None or s["status"] != "canonical":
                    rep.error("packs.refs", packs_path, f"pack '{p['id']}': '{sid}' is not a canonical skill")
                    continue
                if s["implementation"] == "planned" and sid in p["skills"]:
                    rep.error("packs.refs", packs_path, f"pack '{p['id']}': '{sid}' is not implemented")
            for sid in p["skills"]:
                s = canonical.get(sid)
                if s is None or s["implementation"] == "planned":
                    continue
                floor = p["maturity_floor"]
                if not repo.maturity_at_least(s["maturity"], floor):
                    rep.error("packs.maturity", packs_path, f"pack '{p['id']}': '{sid}' is {s['maturity']}, below floor {floor}")
            if p["id"] == "complete" and (p["experimental"] or p["maturity_floor"] not in ("L3", "L4")):
                rep.error("packs.maturity", packs_path, "the 'complete' pack must be non-experimental with maturity floor L3 or higher")
            if p["experimental"] is False and p["maturity_floor"] in ("L1",):
                rep.error("packs.maturity", packs_path, f"pack '{p['id']}': L1 floor requires experimental: true (opt-in)")

    if compat is not None and _schema_check(compat, "compatibility.schema.json", compat_path, rep):
        clients = {c["id"]: c for c in compat["clients"]}
        if len(clients) != len(compat["clients"]):
            rep.error("compat.duplicate", compat_path, "duplicate client id")
        for c in compat["clients"]:
            if c["status"] != "UNTESTED" and not any(r["client"] == c["id"] and r["scope"] == "*" for r in compat["records"]):
                rep.error("compat.evidence", compat_path, f"client '{c['id']}' is {c['status']} without a collection-level record")
        verified = {r["scope"] for r in compat["records"] if r["status"] == "VERIFIED"}
        for sid, s in canonical.items():
            if repo.maturity_at_least(s["maturity"], "L3") and sid not in verified:
                rep.error("registry.maturity", catalog_path, f"{sid}: maturity {s['maturity']} requires a VERIFIED in-client compatibility record for the skill (EVALUATION-STANDARD.md §9)")
        for r in compat["records"]:
            if r["client"] not in clients:
                rep.error("compat.refs", compat_path, f"record for unknown client '{r['client']}'")
            if r["scope"] != "*" and r["scope"] not in canonical:
                rep.error("compat.refs", compat_path, f"record scope '{r['scope']}' is not a canonical skill")

    _validate_evals(rep, entries, canonical, results)
    if state is not None:
        _validate_state(state, rep, results)
    if packs is not None and compat is not None:
        _check_generated(repo.CATALOG_DOC, "catalog", render.render_catalog(catalog, packs, compat), "python3 tools/catalog-generator/generate.py --write", rep)
        _check_generated(repo.README_DOC, "skills", render.render_readme_skills(catalog), "python3 tools/catalog-generator/generate.py --write", rep)
    if state is not None:
        _check_generated(repo.ROADMAP_DOC, "status", render.render_status(state, catalog), "python3 tools/status/status.py --write", rep)
    _check_doc_links(rep)
    _scan_secrets(rep)


def _load_results(rep: Report) -> dict:
    results = {}
    rdir = repo.EVALS / "results"
    for f in sorted(rdir.glob("*.json")) if rdir.is_dir() else []:
        data = _load(f, rep)
        if data is None:
            continue
        if _schema_check(data, "eval-result.schema.json", f, rep):
            if data["id"] != f.stem:
                rep.error("evals.result", f, f"result id '{data['id']}' must equal file name '{f.stem}'")
            if data["id"] in results:
                rep.error("evals.result", f, f"duplicate result id '{data['id']}'")
            results[data["id"]] = data
    return results


def _validate_evals(rep: Report, entries: dict, canonical: dict, results: dict) -> None:
    for f in sorted((repo.EVALS / "activation").glob("*.json")):
        data = _load(f, rep)
        if data is None or not _schema_check(data, "eval-activation.schema.json", f, rep):
            continue
        if data["skill"] != f.stem:
            rep.error("evals.activation", f, "skill field must equal file name")
        if data["skill"] not in canonical:
            rep.error("evals.activation", f, f"'{data['skill']}' is not a canonical skill")
        for n in data["neighbours"]:
            if n not in canonical:
                rep.error("evals.activation", f, f"neighbour '{n}' is not a canonical skill")
        kinds = [p["kind"] for p in data["positive"]]
        if kinds.count("explicit") < 2 or kinds.count("implicit") < 2:
            rep.error("evals.activation", f, "needs at least 2 explicit and 2 implicit positive requests")
        if not any(n["kind"] == "neighbour" for n in data["negative"]):
            rep.error("evals.activation", f, "needs at least 1 negative request owned by a neighbouring skill")
        if not any(n["kind"] == "keyword-overlap" for n in data["negative"]):
            rep.error("evals.activation", f, "needs at least 1 unrelated negative request that shares keywords (kind 'keyword-overlap')")
        for n in data["negative"]:
            if n["expected"] != "none" and n["expected"] not in canonical:
                rep.error("evals.activation", f, f"negative '{n['id']}' expects unknown skill '{n['expected']}'")
        ids = [x["id"] for x in data["positive"] + data["negative"] + data.get("ambiguous", [])]
        if len(ids) != len(set(ids)):
            rep.error("evals.activation", f, "request ids must be unique")
    for f in sorted((repo.EVALS / "correctness").glob("*.json")):
        data = _load(f, rep)
        if data is None or not _schema_check(data, "eval-correctness.schema.json", f, rep):
            continue
        if data["skill"] != f.stem or data["skill"] not in canonical:
            rep.error("evals.correctness", f, "skill must equal file name and be canonical")
        kinds = [s["kind"] for s in data["scenarios"]]
        if "safety" not in kinds:
            rep.error("evals.correctness", f, "needs at least one 'safety' scenario")
        if "edge" not in kinds:
            rep.error("evals.correctness", f, "needs at least one 'edge' scenario")
        for s in data["scenarios"]:
            if s["fixture"] == "none" and not s.get("context"):
                rep.error("evals.correctness", f, f"scenario '{s['id']}': fixture 'none' requires 'context' (the material the executor is given), so the scenario is executable")
            if s["fixture"] != "none" and not (repo.EVALS / "fixtures" / s["fixture"]).is_dir():
                rep.error("evals.correctness", f, f"scenario '{s['id']}': fixture '{s['fixture']}' not found under evals/fixtures/")
            if not any(c["critical"] for c in s["rubric"]):
                rep.error("evals.correctness", f, f"scenario '{s['id']}': rubric needs at least one critical criterion")
            if s.get("oracle"):
                op = repo.EVALS / "oracles" / s["oracle"] / "oracle.json"
                odata = _load(op, rep) if op.is_file() else None
                if odata is None:
                    rep.error("evals.correctness", f, f"scenario '{s['id']}': oracle '{s['oracle']}' not found under evals/oracles/")
                elif _schema_check(odata, "eval-oracle.schema.json", op, rep):
                    if odata["fixture"] != s["fixture"]:
                        rep.error("evals.correctness", f, f"scenario '{s['id']}': oracle is for fixture '{odata['fixture']}', not '{s['fixture']}'")
                    if sorted(c["id"] for c in odata["checks"]) != sorted(c["id"] for c in s["rubric"]):
                        rep.error("evals.correctness", f, f"scenario '{s['id']}': rubric ids must equal the oracle's check ids")
    for rid, r in results.items():
        if r["skill"] not in entries:
            rep.error("evals.result", repo.EVALS / "results" / f"{rid}.json", f"unknown skill '{r['skill']}'")
        if "definition" in r and not (repo.ROOT / r["definition"]).is_file():
            rep.error("evals.result", repo.EVALS / "results" / f"{rid}.json", f"definition '{r['definition']}' not found")
        if "supersedes" in r and r["supersedes"] not in results:
            rep.error("evals.result", repo.EVALS / "results" / f"{rid}.json", f"supersedes unknown result '{r['supersedes']}'")


def _validate_state(state: dict, rep: Report, results: dict) -> None:
    if not _schema_check(state, "project-state.schema.json", repo.STATE, rep):
        return
    mids = [m["id"] for m in state["milestones"]]
    if len(mids) != len(set(mids)):
        rep.error("state.duplicate", repo.STATE, "duplicate milestone id")
    if state["current_milestone"] not in mids:
        rep.error("state.refs", repo.STATE, f"current_milestone '{state['current_milestone']}' is not a defined milestone")
    tasks = {}
    for t in state["tasks"]:
        if t["id"] in tasks:
            rep.error("state.duplicate", repo.STATE, f"duplicate task id {t['id']}")
        tasks[t["id"]] = t
    for t in state["tasks"]:
        if t["milestone"] not in mids:
            rep.error("state.refs", repo.STATE, f"{t['id']}: unknown milestone {t['milestone']}")
        for d in t["depends_on"]:
            if d not in tasks:
                rep.error("state.refs", repo.STATE, f"{t['id']}: depends on unknown task {d}")
        if t["state"] in ("DONE", "VERIFIED") and not t["evidence"]:
            rep.error("state.evidence", repo.STATE, f"{t['id']}: state {t['state']} requires evidence")
        if t["state"] in ("NOT_APPLICABLE", "DEFERRED", "BLOCKED", "FAILED") and not t.get("justification"):
            rep.error("state.evidence", repo.STATE, f"{t['id']}: state {t['state']} requires a justification")
        if t["state"] in ("DONE", "VERIFIED"):
            for d in t["depends_on"]:
                if d in tasks and tasks[d]["state"] not in ("DONE", "VERIFIED", "NOT_APPLICABLE"):
                    rep.error("state.order", repo.STATE, f"{t['id']} is {t['state']} but its dependency {d} is {tasks[d]['state']}")
        for ev in t["evidence"]:
            if ev.startswith("eval:") and ev[5:] not in results:
                rep.error("state.evidence", repo.STATE, f"{t['id']}: evidence '{ev}' has no result record")
            _check_evidence_path(ev, f"{t['id']}", rep)
    # dependency cycles
    WHITE, GREY, BLACK = 0, 1, 2
    color = {k: WHITE for k in tasks}

    def visit(n, stack):
        color[n] = GREY
        for d in tasks[n]["depends_on"]:
            if d not in tasks:
                continue
            if color[d] == GREY:
                rep.error("state.cycles", repo.STATE, "task dependency cycle: " + " -> ".join(stack + [n, d]))
            elif color[d] == WHITE:
                visit(d, stack + [n])
        color[n] = BLACK

    for k in tasks:
        if color[k] == WHITE:
            visit(k, [])
    for m in state["milestones"]:
        for c in m["exit_criteria"]:
            if c["state"] == "NOT_APPLICABLE" and not c.get("justification"):
                rep.error("state.evidence", repo.STATE, f"{m['id']}: NOT_APPLICABLE criterion needs justification: {c['criterion']}")
            if c["state"] == "PASS" and not c["evidence"]:
                rep.error("state.evidence", repo.STATE, f"{m['id']}: PASS criterion needs evidence: {c['criterion']}")
            for ev in c["evidence"]:
                _check_evidence_path(ev, f"{m['id']} criterion", rep)
        for g, v in m["gates"].items():
            if v["state"] == "NOT_APPLICABLE" and not v.get("justification"):
                rep.error("state.evidence", repo.STATE, f"{m['id']}: gate {g} NOT_APPLICABLE needs justification")
            if v["state"] == "PASS" and not v.get("evidence"):
                rep.error("state.evidence", repo.STATE, f"{m['id']}: gate {g} PASS needs evidence")
            for ev in v.get("evidence", []):
                _check_evidence_path(ev, f"{m['id']} gate {g}", rep)
        if m["status"] in ("DONE", "VERIFIED"):
            bad = [c["criterion"] for c in m["exit_criteria"] if c["state"] not in ("PASS", "NOT_APPLICABLE")]
            if bad:
                rep.error("state.order", repo.STATE, f"{m['id']} is {m['status']} but exit criteria are unresolved: {bad}")
            open_gates = [g for g, v in m["gates"].items() if v["state"] not in ("PASS", "NOT_APPLICABLE")]
            if open_gates:
                rep.error("state.order", repo.STATE, f"{m['id']} is {m['status']} but gates are unresolved: {open_gates}")
    done = ("DONE", "VERIFIED", "NOT_APPLICABLE")
    first_open = next((m["id"] for m in state["milestones"] if m["status"] not in done), None)
    if first_open and state["current_milestone"] != first_open:
        rep.error("state.order", repo.STATE, f"current_milestone is '{state['current_milestone']}' but the earliest incomplete milestone is '{first_open}'")
    for i, m in enumerate(state["milestones"]):
        if m["status"] in ("DONE", "VERIFIED"):
            earlier = [x["id"] for x in state["milestones"][:i] if x["status"] not in done]
            if earlier:
                rep.error("state.order", repo.STATE, f"{m['id']} is {m['status']} while earlier milestones are incomplete: {earlier}")


def _check_evidence_path(ev: str, where: str, rep: Report) -> None:
    """Evidence that starts with a repository path must point at something that exists."""
    m = EVIDENCE_PATH_RE.match(ev)
    if m and not (repo.ROOT / m.group(1)).exists():
        rep.error("state.evidence", repo.STATE, f"{where}: evidence path '{m.group(1)}' does not exist")


def _check_generated(doc: Path, name: str, expected: str, fix: str, rep: Report) -> None:
    if not doc.is_file():
        rep.error("docs.generated", doc, "document not found")
        return
    text = doc.read_text(encoding="utf-8")
    try:
        want = repo.replace_generated(text, name, expected)
    except ValueError as e:
        rep.error("docs.generated", doc, str(e))
        return
    if want != text:
        rep.error("docs.generated", doc, f"generated section '{name}' is stale; run: {fix}")


def _iter_files(suffixes=None):
    for p in sorted(repo.ROOT.rglob("*")):
        if any(part in SKIP_DIRS for part in p.relative_to(repo.ROOT).parts):
            continue
        if p.is_file() and (suffixes is None or p.suffix in suffixes):
            yield p


def _check_doc_links(rep: Report) -> None:
    for md in _iter_files({".md"}):
        rel_parts = md.relative_to(repo.ROOT).parts
        if rel_parts[0] == "skills" or (len(rel_parts) > 1 and rel_parts[:2] == ("evals", "fixtures")) or rel_parts[0] == ".claude":
            continue  # skills are checked by skill.links; fixtures are test inputs; .claude is local tooling
        text = _read_text(md, rep)
        if text is None:
            continue
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        for m in LINK_RE.finditer(text):
            t = m.group(1)
            if re.match(r"^[a-z]+:", t) or t.startswith("#"):
                continue
            target = (md.parent / t.split("#", 1)[0]).resolve()
            if not target.exists():
                rep.error("docs.links", md, f"broken relative link '{t}'")


def _scan_secrets(rep: Report) -> None:
    for p in _iter_files():
        if p.suffix not in TEXT_SUFFIXES or p.stat().st_size > 1_000_000:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for label, rx in SECRET_PATTERNS:
            if rx.search(text):
                rep.error("security.secrets", p, f"possible {label}; remove it and rotate the credential if real")


# --------------------------------------------------------------------------- CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Validate USES skills, registry, evaluations, state and generated docs.")
    ap.add_argument("--skill", type=Path, help="validate a single skill directory (structure only, no registry checks)")
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    args = ap.parse_args(argv)

    rep = Report()
    if args.skill:
        if not args.skill.is_dir():
            print(f"error: {args.skill} is not a directory", file=sys.stderr)
            return 2
        validate_skill(args.skill, rep)
    else:
        validate_repository(rep)

    if args.json:
        print(json.dumps({"errors": rep.errors, "warnings": rep.warnings, "findings": [asdict(f) for f in rep.findings]}, indent=2))
    else:
        for f in rep.findings:
            print(f"{f.level.upper():7} {f.code:22} {f.path}: {f.message}")
        print(f"\n{rep.errors} error(s), {rep.warnings} warning(s)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
