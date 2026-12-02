#!/bin/sh
# Clean-install and first-use scenarios for the v0.9.0 RC audit.
# Runs from a fresh public clone, with an empty HOME and a minimal PATH (system python3 + git only).
# Usage: env -i HOME=$S/home PATH=/usr/bin:/bin sh clean_install.sh <clone> <workdir>
set -u
CLONE=$1; W=$2
I="python3 $CLONE/tools/installer/install.py"
pass=0; fail=0
check() { # name, expected-rc, command...
  name=$1; exp=$2; shift 2
  out=$("$@" 2>&1); rc=$?
  if [ "$rc" = "$exp" ]; then pass=$((pass+1)); echo "PASS  $name (rc=$rc)"; else fail=$((fail+1)); echo "FAIL  $name (rc=$rc, expected $exp)"; echo "$out" | sed 's/^/      /' | head -12; fi
}
assert() { name=$1; shift; if "$@"; then pass=$((pass+1)); echo "PASS  $name"; else fail=$((fail+1)); echo "FAIL  $name"; fi; }

echo "python: $(python3 --version 2>&1)   git: $(git --version)   HOME=$HOME"
rm -rf "$W"; mkdir -p "$W/app"; (cd "$W/app" && git init -q)
cd "$CLONE"

# --- discovery and first use, exactly as documented in installation.md
check "list"                                   0 $I list
check "list --pack essential"                  0 $I list --pack essential
check "single install refused without opt-in"  2 $I install debugging --client claude --project "$W/app"
assert "refusal changed nothing"               test ! -e "$W/app/.claude"
check "single install (claude)"                0 $I install debugging --client claude --project "$W/app" --allow-experimental
assert "only the one skill + state dir exist"  test "$(ls -A "$W/app/.claude/skills" | tr '\n' ' ')" = ".uses debugging "
assert "installed copy byte-identical"         diff -r "$CLONE/skills/debugging" "$W/app/.claude/skills/debugging"
check "installed copy validates standalone"    0 python3 tools/validator/validate.py --skill "$W/app/.claude/skills/debugging"
check "status (claude)"                        0 $I status --client claude --project "$W/app"
check "re-install is idempotent"               0 $I install debugging --client claude --project "$W/app" --allow-experimental
check "unknown skill refused"                  2 $I install no-such-skill --client claude --project "$W/app" --allow-experimental
check "pack dry-run (copilot)"                 0 $I install --pack essential --client copilot --project "$W/app" --allow-experimental --dry-run
assert "dry-run wrote nothing"                 test ! -e "$W/app/.github"
check "pack install (copilot)"                 0 $I install --pack essential --client copilot --project "$W/app" --allow-experimental
check "status (copilot)"                       0 $I status --client copilot --project "$W/app"

# --- integrity: tamper detection, protection, force with backup
echo "tampered" >> "$W/app/.claude/skills/debugging/SKILL.md"
check "tamper detected by status"              1 $I status --client claude --project "$W/app"
check "update refuses modified"                1 $I update --client claude --project "$W/app"
check "uninstall refuses modified"             1 $I uninstall debugging --client claude --project "$W/app"
check "update --force replaces"                0 $I update --client claude --project "$W/app" --force
assert "forced update restored source bytes"   diff -r "$CLONE/skills/debugging" "$W/app/.claude/skills/debugging"
check "rollback restores the tampered copy"    0 $I rollback --client claude --project "$W/app"
assert "tampered copy is back"                 grep -q tampered "$W/app/.claude/skills/debugging/SKILL.md"
check "update --force again"                   0 $I update --client claude --project "$W/app" --force

# --- version pinning and update across a real older commit (no tags exist; use a commit)
OLD=$(git rev-list -n1 --before=2026-11-30T00:00 HEAD)
check "install older version via --ref --pin"  0 $I install code-review --dest "$W/pinned" --ref "$OLD" --pin --allow-experimental
check "bulk update skips pinned"               0 $I update --dest "$W/pinned"
assert "pinned stays at old source"            grep -q "git:$OLD" "$W/pinned/.uses/manifest.json"
check "named update moves pinned"              0 $I update code-review --dest "$W/pinned"
assert "now matches working tree"              diff -r "$CLONE/skills/code-review" "$W/pinned/code-review"
check "rollback to pinned old version"         0 $I rollback --dest "$W/pinned"
assert "old version restored"                  grep -q "git:$OLD" "$W/pinned/.uses/manifest.json"
check "rollback the install itself"            0 $I rollback --dest "$W/pinned"
assert "nothing left after full rollback"      test -z "$(ls "$W/pinned" | grep -v '^$')"
check "rollback with no snapshot errors"       2 $I rollback --dest "$W/pinned"
check "unknown ref refused"                    2 $I install code-review --dest "$W/x" --ref does-not-exist --allow-experimental
check "documented example --ref 38aedae"        0 $I install code-review --dest "$W/tagref" --ref 38aedae --allow-experimental

# --- foreign directory conflict
mkdir -p "$W/foreign/debugging"; echo mine > "$W/foreign/debugging/SKILL.md"
check "foreign dir is a conflict"              1 $I install debugging --dest "$W/foreign" --allow-experimental
assert "foreign dir untouched"                 test "$(cat "$W/foreign/debugging/SKILL.md")" = "mine"

# --- uninstall + rollback
check "uninstall"                              0 $I uninstall debugging --client claude --project "$W/app"
assert "skill removed"                         test ! -e "$W/app/.claude/skills/debugging"
check "rollback uninstall"                     0 $I rollback --client claude --project "$W/app"
assert "skill restored"                        diff -r "$CLONE/skills/debugging" "$W/app/.claude/skills/debugging"

# --- every skill independently, into its own empty destination
n=0; bad=""
for d in "$CLONE"/skills/*/; do
  sid=$(basename "$d")
  if python3 "$CLONE/tools/installer/install.py" install "$sid" --dest "$W/each/$sid/skills" --allow-experimental >/dev/null 2>&1 \
     && diff -r "$d" "$W/each/$sid/skills/$sid" >/dev/null \
     && [ "$(ls "$W/each/$sid/skills")" = "$sid" ] \
     && python3 tools/validator/validate.py --skill "$W/each/$sid/skills/$sid" >/dev/null 2>&1; then n=$((n+1)); else bad="$bad $sid"; fi
done
total=$(ls -d "$CLONE"/skills/*/ | wc -l | tr -d ' ')
assert "each skill installs and validates alone ($n/$total)${bad:+ failed:$bad}" test "$n" = "$total"

# --- tampered state from a cloned project must never reach outside DEST (SEC-01)
mkdir -p "$W/victim" "$W/evil/.uses/backups/1"; echo keep > "$W/victim/keep"
printf '{"op":"install","skills":["../victim"],"present":[],"time":"t","had_manifest":false}' > "$W/evil/.uses/backups/1/meta.json"
check "crafted rollback refused"               2 $I rollback --dest "$W/evil"
printf '{"op":"install","skills":["%s"],"present":[],"time":"t","had_manifest":false}' "$W/victim" > "$W/evil/.uses/backups/1/meta.json"
check "crafted absolute-path rollback refused" 2 $I rollback --dest "$W/evil"
assert "victim directory intact"               test -f "$W/victim/keep"

echo "TOTAL: $pass passed, $fail failed"
