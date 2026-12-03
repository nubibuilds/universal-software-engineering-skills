#!/bin/sh
# v1.0.0 readiness: upgrade path from the v0.9.0 tag to HEAD, and reproducibility of a candidate archive + checksums.
# Usage: env -i HOME=<empty> PATH=/usr/bin:/bin sh upgrade_and_artifact.sh <clone> <workdir>
set -u
CLONE=$1; W=$2; I="python3 $CLONE/tools/installer/install.py"; pass=0; fail=0
check() { name=$1; exp=$2; shift 2; out=$("$@" 2>&1); rc=$?
  if [ "$rc" = "$exp" ]; then pass=$((pass+1)); echo "PASS  $name (rc=$rc)"; else fail=$((fail+1)); echo "FAIL  $name (rc=$rc, expected $exp)"; echo "$out" | sed 's/^/      /' | head -12; fi; }
assert() { name=$1; shift; if "$@"; then pass=$((pass+1)); echo "PASS  $name"; else fail=$((fail+1)); echo "FAIL  $name"; fi; }
echo "python: $(python3 --version 2>&1)   git: $(git --version)   HEAD: $(git -C "$CLONE" rev-parse --short HEAD)"
rm -rf "$W"; mkdir -p "$W"; cd "$CLONE"
# --- upgrade: v0.9.0 tag -> HEAD, every skill of the core-alpha + operations + lifecycle sets (all 36)
check "install all 36 from tag v0.9.0"        0 $I install $(ls skills) --dest "$W/up" --ref v0.9.0 --allow-experimental
assert "manifest records the tag source"      grep -q '"git:v0.9.0' "$W/up/.uses/manifest.json"
check "status after tag install"              0 $I status --dest "$W/up"
check "update all to HEAD"                    0 $I update --dest "$W/up"
n=0; for d in skills/*/; do sid=$(basename "$d"); diff -r "$d" "$W/up/$sid" >/dev/null && n=$((n+1)); done
assert "all 36 match HEAD after update ($n)"  test "$n" = "$(ls skills | wc -l | tr -d ' ')"
check "rollback the update"                   0 $I rollback --dest "$W/up"
assert "rollback restored the v0.9.0 manifest" grep -q '"git:v0.9.0' "$W/up/.uses/manifest.json"
git archive v0.9.0 skills/debugging | tar -x -C "$W" && assert "rolled-back debugging equals tag v0.9.0" diff -r "$W/skills/debugging" "$W/up/debugging"
# --- candidate archive: reproducible bytes and verifiable checksums (feasibility only; nothing is published)
for k in 1 2; do mkdir -p "$W/a$k"; git archive --format=tar.gz --prefix=uses-candidate/ HEAD skills registry LICENSE NOTICE > "$W/a$k/uses-candidate.tar.gz"; (cd "$W/a$k" && shasum -a 256 uses-candidate.tar.gz > SHA256SUMS); done
assert "archive is byte-reproducible"         cmp -s "$W/a1/uses-candidate.tar.gz" "$W/a2/uses-candidate.tar.gz"
check "checksum verifies"                     0 sh -c "cd '$W/a1' && shasum -a 256 -c SHA256SUMS"
cp "$W/a1/uses-candidate.tar.gz" "$W/bad.tar.gz"; printf x >> "$W/bad.tar.gz"; sed 's/uses-candidate/bad/' "$W/a1/SHA256SUMS" > "$W/BADSUMS"
check "tampered archive fails checksum"       1 sh -c "cd '$W' && shasum -a 256 -c BADSUMS"
mkdir -p "$W/x" && tar -xzf "$W/a1/uses-candidate.tar.gz" -C "$W/x"
assert "extracted skills equal HEAD"          diff -r skills "$W/x/uses-candidate/skills"
n=0; for d in "$W"/x/uses-candidate/skills/*/; do python3 tools/validator/validate.py --skill "$d" >/dev/null 2>&1 && n=$((n+1)); done
assert "every extracted skill validates ($n)"  test "$n" = "$(ls skills | wc -l | tr -d ' ')"
assert "no .claude/ (maintainer tooling) in archive" test ! -e "$W/x/uses-candidate/.claude"
echo "SHA256 (candidate, HEAD): $(cut -d' ' -f1 "$W/a1/SHA256SUMS")"
echo "TOTAL: $pass passed, $fail failed"
