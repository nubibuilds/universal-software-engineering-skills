# Installing USES skills

USES skills are plain [Agent Skills](https://agentskills.io/specification) directories. You can copy a directory by hand, or use the installer, which also tracks versions, protects local edits, and can undo its own changes.

## Requirements

- Python 3.10 or later. The installer uses only the standard library.
- A clone of this repository. The installer reads skills from the clone and never downloads anything.
- `git`, only if you install from a tagged or older version (`--ref`).

## Choose where the skills go

| Client | Project-scope directory | How this was verified |
|---|---|---|
| Claude Code | `<project>/.claude/skills/` | Claude Code 2.1.314 listed an installed skill in its `init` event (2026-11-30) |
| GitHub Copilot CLI | `<project>/.github/skills/` | `copilot skill list` 1.0.117 listed an installed skill as a project skill (2026-11-30) |

`--client claude` and `--client copilot` select these directories, relative to `--project` (default: the current directory).

For any other location, such as a user-level directory or another client, check that client's own documentation and pass the directory with `--dest`. USES has not verified any user-scope path or any other client. See `registry/compatibility.json` for what has been tested.

## Name collisions with a client's own skills

A client may ship skills of its own. `python3 tools/integration/integration.py` lists the collisions USES knows of. In Claude Code, a project skill named `code-review` replaces the bundled skill of the same name for that project, so installing USES `code-review` changes what that name does there ([Claude Code skills documentation](https://code.claude.com/docs/en/skills), checked 2026-11-29; recorded in `evals/interoperability/client-builtins.json`). Uninstall it to get the bundled skill back.

## Experimental skills need an explicit opt-in

Every skill below maturity L2 is experimental, and so is every pack marked `experimental`. The installer refuses to install them unless you pass `--allow-experimental`. As of this release, every USES skill is L1, so every install needs the flag. Maturity levels are defined in `docs/specifications/EVALUATION-STANDARD.md` §9.

## Common tasks

Run every command from the root of the clone.

```sh
# See what is available
python3 tools/installer/install.py list
python3 tools/installer/install.py list --pack essential

# Install one skill into a project for Claude Code
python3 tools/installer/install.py install debugging --client claude --project ~/code/my-app --allow-experimental

# Install a pack, previewing first
python3 tools/installer/install.py install --pack essential --client copilot --project ~/code/my-app --allow-experimental --dry-run
python3 tools/installer/install.py install --pack essential --client copilot --project ~/code/my-app --allow-experimental

# Check what is installed, what changed locally, and what can be updated
python3 tools/installer/install.py status --client claude --project ~/code/my-app

# Update everything that is not pinned
git pull
python3 tools/installer/install.py update --client claude --project ~/code/my-app

# Remove a skill
python3 tools/installer/install.py uninstall debugging --client claude --project ~/code/my-app

# Undo the last install, update or uninstall
python3 tools/installer/install.py rollback --client claude --project ~/code/my-app
```

## Version pinning

- `--ref <git-ref>` installs or updates from a commit or tag of your clone instead of the working tree. For example, `--ref 38aedae` uses the skills as they were at that commit. No release has been tagged yet. Once one is, `--ref <tag>` pins to it in the same way.
- `--pin` marks a skill as pinned. A bulk `update` (no skill names) skips pinned skills. `update <skill>` still moves a pinned skill when you name it, and the pin stays on. `pin` and `unpin` change the flag later.

## What the installer protects

| Situation | What happens |
|---|---|
| A directory with the same name exists, but USES did not install it | Reported as a conflict and never touched |
| You edited an installed skill | `status` shows `modified`. `update` and `uninstall` refuse it unless you pass `--force`, and `--force` backs it up first |
| An update, install or uninstall fails part-way | Each skill is copied to `.uses/staging/` first, so one skill is never left half-copied. Skills already replaced earlier in the same command stay replaced. Run `rollback` to restore the snapshot taken before the command started |
| You want to undo a change | `rollback` restores the most recent snapshot from `.uses/backups/` and then deletes that snapshot. Run it again to go one step further back |
| A source skill contains a symlink, or a `--ref` archive contains anything other than plain files and directories | Refused |
| `.uses/` names a skill that is not a plain skill ID, such as `../x` (for example, state committed in a project you cloned) | Every command refuses and changes nothing. `doctor.py` reports the problem |

The installer keeps its state in `<skill directory>/.uses/`: `manifest.json`, which holds each skill's version, source, pin and per-file SHA-256, plus backups and staging. Claude Code 2.1.314 and Copilot CLI 1.0.117 both ignored this directory when they discovered skills (2026-11-30). Delete `.uses/` only if you also want to forget what USES installed.

## Installing by hand

Copy `skills/<id>/` into the client's skill directory. Every skill works on its own, and the skills it mentions by name are optional neighbours. A skill you copy by hand is not in the manifest, so the installer treats it as yours: it reports it as a conflict and never overwrites it.
