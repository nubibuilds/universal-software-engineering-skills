#!/usr/bin/env python3
"""Install, update, pin, uninstall and roll back USES skills in a client's skill directory.

Sources are local only: this checkout (default) or a git ref of it (--ref, for version pinning). Nothing is
downloaded. The tool copies canonical skill directories; it never generates or rewrites skill content.

    install.py list [--pack ID]
    install.py install SKILL... | --pack ID   (--dest DIR | --client claude|copilot [--project DIR])
               [--ref GIT_REF] [--pin] [--allow-experimental] [--dry-run]
    install.py status   (--dest DIR | --client ...)
    install.py update   [SKILL...] (--dest ... ) [--ref GIT_REF] [--force] [--dry-run]
    install.py pin | unpin SKILL... (--dest ...)
    install.py uninstall SKILL... (--dest ...) [--force] [--dry-run]
    install.py rollback (--dest ...) [--dry-run]

Safety rules (MASTER_PROMPT.md §25):
- A directory in DEST that USES did not install is a conflict: it is never overwritten or removed.
- A USES-installed skill whose files changed since installation is "modified": update and uninstall refuse it
  unless --force, and --force backs it up first.
- Every mutating command snapshots what it will replace into DEST/.uses/backups/<n>/ first; `rollback` restores the
  most recent snapshot. Each skill is staged in DEST/.uses/staging/ and moved into place, so a failed copy never
  leaves a half-written skill; skills replaced earlier in the same command are restored by `rollback`.
- Skills below L2 are experimental and need --allow-experimental (MASTER_PROMPT.md §16: explicit opt-in).

The manifest DEST/.uses/manifest.json records each skill's version, source, pin and per-file SHA-256.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from usestools import frontmatter, repo  # noqa: E402

STATE_DIR = ".uses"
MANIFEST = "manifest.json"
SKIP = {"__pycache__", ".DS_Store"}
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Project-scope paths verified by in-client runs (docs/verification/v0.3.0-evaluation-design.md §3). Any other
# location, including user scope, is given explicitly with --dest after checking the client's documentation.
CLIENT_DIRS = {"claude": ".claude/skills", "copilot": ".github/skills"}


class InstallError(Exception):
    pass


def check_ids(sids, where: str) -> list[str]:
    """Refuse any skill id that is not a plain directory name, wherever it came from (arguments, manifest, backups).

    State under DEST/.uses/ can arrive from elsewhere, for example committed in a cloned project, so ids read from it
    are untrusted: an id such as '../x' or '/x' would otherwise make rollback or uninstall delete paths outside DEST.
    """
    for sid in sids:
        if not isinstance(sid, str) or not ID_RE.match(sid):
            raise InstallError(f"invalid skill id {sid!r} in {where}; nothing was changed")
    return list(sids)


# ---------------------------------------------------------------- sources

class Source:
    """Skill directories at the working tree (ref None) or exported from a git ref of this repository."""

    def __init__(self, ref: str | None):
        self.ref = ref
        self._tmp = None
        if ref is None:
            self.skills = repo.SKILLS
            self.label = "working-tree"
            return
        if not re.fullmatch(r"[A-Za-z0-9._/@^~-]+", ref) or ref.startswith("-"):
            raise InstallError(f"invalid git ref: {ref!r}")
        sha = subprocess.run(["git", "rev-parse", "--verify", f"{ref}^{{commit}}"], cwd=repo.ROOT, capture_output=True, text=True)
        if sha.returncode:
            raise InstallError(f"git ref not found in {repo.ROOT.name}: {ref}")
        self._tmp = Path(tempfile.mkdtemp(prefix="uses-src-"))
        archive = subprocess.run(["git", "archive", "--format=tar", sha.stdout.strip(), "skills"], cwd=repo.ROOT, capture_output=True)
        if archive.returncode:
            raise InstallError(f"git archive failed for {ref}: {archive.stderr.decode(errors='replace').strip()}")
        import io
        import tarfile
        with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
            for m in tar.getmembers():  # refuse anything that is not a plain file or directory inside skills/
                if not (m.isfile() or m.isdir()) or m.name.startswith("/") or ".." in Path(m.name).parts:
                    raise InstallError(f"unsafe archive member at {ref}: {m.name}")
            if hasattr(tarfile, "data_filter"):
                tar.extractall(self._tmp, filter="data")
            else:  # Python < 3.12: members were checked above
                tar.extractall(self._tmp)
        self.skills = self._tmp / "skills"
        self.label = f"git:{ref}@{sha.stdout.strip()[:12]}"

    def close(self):
        if self._tmp:
            shutil.rmtree(self._tmp, ignore_errors=True)

    def available(self) -> list[str]:
        return sorted(p.parent.name for p in self.skills.glob("*/SKILL.md")) if self.skills.is_dir() else []

    def version(self, sid: str) -> str:
        fm = frontmatter.parse((self.skills / sid / "SKILL.md").read_text(encoding="utf-8"))
        return ((fm.fields or {}).get("metadata") or {}).get("version", "unknown")


def catalog() -> dict:
    return {s["id"]: s for s in repo.load_json(repo.REGISTRY / "catalog.json")["skills"]}


def packs() -> dict:
    return {p["id"]: p for p in repo.load_json(repo.REGISTRY / "packs.json")["packs"]}


# ---------------------------------------------------------------- manifest and hashing

def files_of(d: Path) -> dict[str, str]:
    out = {}
    for p in sorted(d.rglob("*")):
        if any(part in SKIP for part in p.relative_to(d).parts):
            continue
        if p.is_symlink():
            raise InstallError(f"symlink in skill directory refused: {p}")
        if p.is_file():
            out[p.relative_to(d).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def load_manifest(dest: Path) -> dict:
    m = dest / STATE_DIR / MANIFEST
    if not m.is_file():
        return {"schema_version": "1.0.0", "skills": {}}
    man = repo.load_json(m)
    check_ids(man.get("skills", {}), str(m))
    return man


def save_manifest(dest: Path, man: dict) -> None:
    (dest / STATE_DIR).mkdir(parents=True, exist_ok=True)
    tmp = dest / STATE_DIR / (MANIFEST + ".tmp")
    tmp.write_text(json.dumps(man, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(dest / STATE_DIR / MANIFEST)


def state_of(dest: Path, sid: str, man: dict) -> str:
    """installed | modified | missing | foreign | absent"""
    d = dest / sid
    entry = man["skills"].get(sid)
    if entry is None:
        return "foreign" if d.exists() else "absent"
    if not d.is_dir():
        return "missing"
    return "installed" if files_of(d) == entry["files"] else "modified"


# ---------------------------------------------------------------- transactions

def backup(dest: Path, sids: list[str], op: str) -> Path:
    root = dest / STATE_DIR / "backups"
    root.mkdir(parents=True, exist_ok=True)
    n = 1 + max([int(p.name) for p in root.iterdir() if p.name.isdigit()] or [0])
    b = root / str(n)
    b.mkdir()
    present = []
    for sid in sids:
        if (dest / sid).is_dir():
            shutil.copytree(dest / sid, b / "skills" / sid, symlinks=True)
            present.append(sid)
    m = dest / STATE_DIR / MANIFEST
    if m.is_file():
        shutil.copy2(m, b / MANIFEST)
    (b / "meta.json").write_text(json.dumps({"op": op, "skills": sids, "present": present, "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
                                             "had_manifest": m.is_file()}, indent=1) + "\n", encoding="utf-8")
    return b


def place(src: Path, dest: Path, sid: str) -> None:
    stage = dest / STATE_DIR / "staging" / sid
    if stage.exists():
        shutil.rmtree(stage)
    shutil.copytree(src / sid, stage, ignore=shutil.ignore_patterns(*SKIP))
    if (dest / sid).exists():
        shutil.rmtree(dest / sid)
    stage.replace(dest / sid)


def entry(source: Source, sid: str, pinned: bool) -> dict:
    return {"version": source.version(sid), "source": source.label, "pinned": pinned,
            "files": files_of(source.skills / sid), "installed": time.strftime("%Y-%m-%d")}


# ---------------------------------------------------------------- commands

def resolve_dest(args) -> Path:
    if args.dest:
        dest = Path(args.dest).expanduser()
    elif args.client:
        dest = Path(args.project or ".").expanduser() / CLIENT_DIRS[args.client]
    else:
        raise InstallError("give --dest DIR or --client claude|copilot")
    if dest.is_symlink():
        raise InstallError(f"destination is a symlink; give the real path: {dest}")
    if (repo.SKILLS.resolve() == dest.resolve()) or repo.SKILLS.resolve() in dest.resolve().parents:
        raise InstallError("destination is inside the USES source skills/ directory")
    return dest


def expand(args, source: Source) -> list[str]:
    sids = list(args.skills or [])
    for pid in getattr(args, "pack", None) or []:
        p = packs().get(pid)
        if p is None:
            raise InstallError(f"unknown pack: {pid} (see `install.py list`)")
        if p.get("experimental") and not args.allow_experimental:
            raise InstallError(f"pack '{pid}' is experimental; re-run with --allow-experimental to opt in")
        sids += p["skills"]
    check_ids(sids, "the command line")
    unknown = [s for s in sids if s not in source.available()]
    if unknown:
        raise InstallError(f"not found in {source.label}: {', '.join(unknown)}")
    return list(dict.fromkeys(sids))


def cmd_list(args) -> int:
    cat = catalog()
    names = packs()[args.pack]["skills"] if args.pack else sorted(s for s in cat if cat[s].get("implementation") == "implemented")
    for sid in names:
        s = cat[sid]
        print(f"{sid:32} {s.get('maturity', '?'):4} v{s.get('version', '?'):8} {s['description'][:70]}")
    if not args.pack:
        print("\npacks: " + ", ".join(f"{p['id']}{' (experimental)' if p.get('experimental') else ''}" for p in packs().values()))
    return 0


def cmd_install(args) -> int:
    dest, source = resolve_dest(args), Source(args.ref)
    try:
        sids = expand(args, source)
        if not sids:
            raise InstallError("name at least one skill or --pack")
        cat = catalog()
        experimental = [s for s in sids if not repo.maturity_at_least(cat.get(s, {}).get("maturity", "none"), "L2")]
        if experimental and not args.allow_experimental:
            raise InstallError(f"experimental (below L2): {', '.join(experimental)}; re-run with --allow-experimental to opt in")
        man = load_manifest(dest)
        plan, problems = [], []
        for sid in sids:
            st = state_of(dest, sid, man)
            if st == "foreign":
                problems.append(f"{sid}: {dest / sid} exists and was not installed by USES (conflict; left untouched)")
            elif st == "modified":
                problems.append(f"{sid}: installed copy has local changes; use `update --force` to replace it (a backup is kept)")
            elif st == "installed":
                same = man["skills"][sid]["files"] == files_of(source.skills / sid)
                print(f"= {sid}: already installed (v{man['skills'][sid]['version']})" + ("" if same else "; use `update` to change it"))
            else:
                plan.append((sid, st))
        for p in problems:
            print(f"! {p}", file=sys.stderr)
        for sid, st in plan:
            print(f"{'~' if args.dry_run else '+'} {sid} v{source.version(sid)} from {source.label}{' (pinned)' if args.pin else ''}")
        if args.dry_run or not plan:
            return 1 if problems else 0
        dest.mkdir(parents=True, exist_ok=True)
        backup(dest, [s for s, _ in plan], "install")
        for sid, _ in plan:
            place(source.skills, dest, sid)
            man["skills"][sid] = entry(source, sid, args.pin)
        save_manifest(dest, man)
        return 1 if problems else 0
    finally:
        source.close()


def cmd_status(args) -> int:
    dest = resolve_dest(args)
    man = load_manifest(dest)
    source = Source(None)
    names = sorted(set(man["skills"]) | {p.name for p in dest.iterdir() if p.is_dir() and p.name != STATE_DIR} if dest.is_dir() else set(man["skills"]))
    rc = 0
    for sid in names:
        st = state_of(dest, sid, man)
        e = man["skills"].get(sid, {})
        note = ""
        if st == "installed" and sid in source.available() and files_of(source.skills / sid) != e["files"]:
            note = f" (update available: v{source.version(sid)})"
        if st in ("modified", "missing"):
            rc = 1
        print(f"{sid:32} {st:10} v{e.get('version', '-'):8} {'pinned ' if e.get('pinned') else ''}{e.get('source', '')}{note}")
    return rc


def cmd_update(args) -> int:
    dest, source = resolve_dest(args), Source(args.ref)
    try:
        man = load_manifest(dest)
        sids = check_ids(args.skills, "the command line") or sorted(man["skills"])
        plan, rc = [], 0
        for sid in sids:
            if sid not in man["skills"]:
                print(f"! {sid}: not installed by USES", file=sys.stderr)
                rc = 1
                continue
            e, st = man["skills"][sid], state_of(dest, sid, man)
            if sid not in source.available():
                print(f"! {sid}: not in {source.label}", file=sys.stderr)
                rc = 1
            elif e.get("pinned") and not args.skills:
                print(f"= {sid}: pinned at v{e['version']} ({e['source']}); name it explicitly or unpin to update")
            elif st == "modified" and not args.force:
                print(f"! {sid}: local changes; re-run with --force to replace them (a backup is kept)", file=sys.stderr)
                rc = 1
            elif st == "installed" and files_of(source.skills / sid) == e["files"]:
                print(f"= {sid}: up to date (v{e['version']})")
            else:
                plan.append(sid)
                print(f"{'~' if args.dry_run else '^'} {sid}: v{e['version']} -> v{source.version(sid)} ({source.label})")
        if args.dry_run or not plan:
            return rc
        backup(dest, plan, "update")
        for sid in plan:
            place(source.skills, dest, sid)
            man["skills"][sid] = entry(source, sid, man["skills"][sid].get("pinned", False) or bool(args.ref and args.pin))
        save_manifest(dest, man)
        return rc
    finally:
        source.close()


def cmd_pin(args, value: bool) -> int:
    dest = resolve_dest(args)
    man = load_manifest(dest)
    check_ids(args.skills, "the command line")
    missing = [s for s in args.skills if s not in man["skills"]]
    if missing:
        raise InstallError(f"not installed by USES: {', '.join(missing)}")
    for sid in args.skills:
        man["skills"][sid]["pinned"] = value
        print(f"{'pinned' if value else 'unpinned'} {sid} at v{man['skills'][sid]['version']}")
    save_manifest(dest, man)
    return 0


def cmd_uninstall(args) -> int:
    dest = resolve_dest(args)
    man = load_manifest(dest)
    plan, rc = [], 0
    for sid in check_ids(args.skills, "the command line"):
        st = state_of(dest, sid, man)
        if st in ("foreign", "absent"):
            print(f"! {sid}: not installed by USES; nothing removed", file=sys.stderr)
            rc = 1
        elif st == "modified" and not args.force:
            print(f"! {sid}: local changes; re-run with --force to remove it (a backup is kept)", file=sys.stderr)
            rc = 1
        else:
            plan.append(sid)
            print(f"{'~' if args.dry_run else '-'} {sid}")
    if args.dry_run or not plan:
        return rc
    backup(dest, plan, "uninstall")
    for sid in plan:
        if (dest / sid).exists():
            shutil.rmtree(dest / sid)
        del man["skills"][sid]
    save_manifest(dest, man)
    return rc


def cmd_rollback(args) -> int:
    dest = resolve_dest(args)
    root = dest / STATE_DIR / "backups"
    snaps = sorted((p for p in root.iterdir() if p.name.isdigit()), key=lambda p: int(p.name)) if root.is_dir() else []
    if not snaps:
        raise InstallError("no backup to roll back to")
    b = snaps[-1]
    meta = repo.load_json(b / "meta.json")
    check_ids(meta["skills"], str(b / "meta.json"))
    check_ids(meta["present"], str(b / "meta.json"))
    if meta["had_manifest"]:
        check_ids(repo.load_json(b / MANIFEST).get("skills", {}), str(b / MANIFEST))
    print(f"{'~' if args.dry_run else '<'} undo {meta['op']} of {', '.join(meta['skills'])} ({meta['time']})")
    if args.dry_run:
        return 0
    for sid in meta["skills"]:
        if (dest / sid).exists():
            shutil.rmtree(dest / sid)
        if sid in meta["present"]:
            shutil.copytree(b / "skills" / sid, dest / sid, symlinks=True)
    if meta["had_manifest"]:
        shutil.copy2(b / MANIFEST, dest / STATE_DIR / MANIFEST)
    else:
        (dest / STATE_DIR / MANIFEST).unlink(missing_ok=True)
    shutil.rmtree(b)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def target(p):
        p.add_argument("--dest", help="skill directory to manage, e.g. ~/.claude/skills (check your client's documentation)")
        p.add_argument("--client", choices=sorted(CLIENT_DIRS), help="project-scope skill directory of a client")
        p.add_argument("--project", help="project root for --client (default: current directory)")

    p = sub.add_parser("list")
    p.add_argument("--pack")
    for name in ("install", "update"):
        p = sub.add_parser(name)
        p.add_argument("skills", nargs="*")
        target(p)
        p.add_argument("--ref", help="install from this git ref of the USES repository (version pinning)")
        p.add_argument("--pin", action="store_true", help="exclude from bulk updates")
        p.add_argument("--dry-run", action="store_true")
        if name == "install":
            p.add_argument("--pack", action="append", help="install a pack's skills; repeatable")
            p.add_argument("--allow-experimental", action="store_true", help="opt in to skills below L2 and experimental packs")
        else:
            p.add_argument("--force", action="store_true", help="replace locally modified skills (backed up first)")
    for name in ("status", "rollback"):
        p = sub.add_parser(name)
        target(p)
        if name == "rollback":
            p.add_argument("--dry-run", action="store_true")
    for name in ("pin", "unpin"):
        p = sub.add_parser(name)
        p.add_argument("skills", nargs="+")
        target(p)
    p = sub.add_parser("uninstall")
    p.add_argument("skills", nargs="+")
    target(p)
    p.add_argument("--force", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    try:
        return {"list": cmd_list, "install": cmd_install, "status": cmd_status, "update": cmd_update,
                "pin": lambda a: cmd_pin(a, True), "unpin": lambda a: cmd_pin(a, False),
                "uninstall": cmd_uninstall, "rollback": cmd_rollback}[args.cmd](args)
    except InstallError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
