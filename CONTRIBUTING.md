# Contributing to USES

Thank you for helping. USES values **effective** skills over **more** skills. A contribution is welcome when it measurably improves how agents do engineering work.

## Ways to contribute

| Contribution | Start with |
|---|---|
| Report a defect in a skill or tool | A bug report issue |
| Propose a new skill | A skill proposal issue. Check `registry/catalog.json` first, because the capability may already be canonical or merged. |
| Improve an existing skill | A pull request with evaluation evidence |
| Report an evaluation you ran (any client) | An evaluation report issue, plus a result record under `evals/results/` |
| Change the ecosystem (schema, distribution, governance) | An RFC (`templates/engineering/rfc.md`) |

## Developer setup

You need Python ≥ 3.10. No packages are required.

```
python3 tools/validator/validate.py          # all deterministic checks
python3 -m unittest discover -s tools/tests  # tooling tests
python3 tools/status/status.py               # project status
```

## Adding or changing a skill

1. Confirm the skill ID is a `canonical` entry in `registry/catalog.json`. Merged IDs cannot be reused.
2. Copy `templates/skill-template/` to `skills/<skill-id>/` and follow `docs/specifications/SKILL-AUTHORING-STANDARD.md`.
3. Add `evals/activation/<skill-id>.json` and `evals/correctness/<skill-id>.json` from `templates/evaluation-template/`.
4. Update the registry entry (`implementation`, `maturity`, `version`, `limitations`, `sources`), then run `python3 tools/catalog-generator/generate.py --write`.
5. Run the validator and the tests. Both must pass.
6. Add a `CHANGELOG.md` entry under `[Unreleased]`.
7. When you claim a maturity above L1, cite executed result IDs in `evaluation.evidence`. A definition file is not evidence.

To try a skill in a real client before submitting it, install it into a scratch project with `python3 tools/installer/install.py install <skill-id> --client claude --project <dir> --allow-experimental`, then check that the client discovers it with `python3 tools/doctor/doctor.py --project <dir> --smoke`.

## Adding a pack or workflow

- **Pack:** add an entry to `registry/packs.json` that lists existing canonical skill IDs. Never copy skill files into a pack. A pack whose members are below L2 must set `"experimental": true`. Say in the pull request why the pack is not a near-duplicate of an existing one.
- **Workflow:** add `workflows/<id>.md` with the fields listed in `workflows/README.md`. Name skills in backticks, and mark any skill that is not implemented yet as `` `skill-id` (planned) ``. `python3 tools/integration/integration.py` checks both rules. A workflow stays experimental until an end-to-end evaluation shows it helps.

## Review

Reviewers check the gates in `governance/quality-gates.md`. For the engineering gate, they confirm:
- the skill has one responsibility, and its `excludes` name the neighbouring skills;
- every workflow step is imperative and verifiable, and decisions have criteria;
- no tool, language, framework, or client is required unless the skill is labelled `specialist`;
- destructive or external actions require authorization;
- "Done when" is measurable and asks for evidence.

## Developer Certificate of Origin (DCO)

Every commit must be signed off under the [Developer Certificate of Origin 1.1](https://developercertificate.org/):

```
git commit -s -m "Describe the change"
```

This adds `Signed-off-by: Your Name <your.email@example.com>`. By signing off, you certify that you have the right to submit the work under the Apache-2.0 licence. CI checks every pull request commit for a sign-off whose email matches the commit author (`tools/validator/check_dco.py`). You can run it locally with `python3 tools/validator/check_dco.py origin/main HEAD`. Since 2026-12-03, branch protection on `main` requires the `validate` check, which includes this DCO step, before a pull request can merge.

## Licence and attribution

Contributions are licensed under Apache-2.0. Do not paste protected standards or copyrighted text. Summarise them in your own words and cite the source. If you adapt material under a compatible licence, keep its attribution and note it in the pull request.

## AI-assisted contributions

AI-assisted contributions are welcome. You are accountable for them: run the checks yourself, and do not submit evaluation results you did not execute.
