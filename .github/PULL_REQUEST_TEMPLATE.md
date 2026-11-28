## Summary

What does this change, and why?

## Type

- [ ] Skill: new or changed (`skills/…`)
- [ ] Evaluation: definition or executed result
- [ ] Registry, schema, or tooling
- [ ] Documentation or governance

## Checks (paste the output summary)

- [ ] `python3 tools/validator/validate.py` reports 0 errors
- [ ] `python3 -m unittest discover -s tools/tests` passes
- [ ] Generated docs regenerated (`tools/catalog-generator/generate.py --write`, `tools/status/status.py --write`)
- [ ] `CHANGELOG.md` updated under `[Unreleased]`

## For skill changes

- [ ] Responsibility and `excludes` boundaries reviewed against neighbouring skills
- [ ] No required language, framework, tool, client, or MCP server (unless `specialist`)
- [ ] Destructive or external actions require authorization
- [ ] Maturity claimed: L_ ; evidence result IDs: …
- [ ] Evaluations re-run per `EVALUATION-STANDARD.md` §8 (list them), or state why they were not

## DCO

- [ ] All commits are signed off (`git commit -s`)
