# Templates

## Skill template (`skill-template/`)

The `skill-template/` directory is not itself a skill. To start a new skill:

1. Copy this directory to `skills/<skill-id>/`, where `<skill-id>` is a canonical entry in `registry/catalog.json`.
2. Set `name` to `<skill-id>` and `metadata.category` to the entry's domain.
3. Replace every `replace-with-...` placeholder and the body sections. Delete the sections that add nothing.
4. Update the registry entry (`implementation`, `maturity`, `version`, `limitations`) and add `evals/activation/<skill-id>.json` and `evals/correctness/<skill-id>.json` from `templates/evaluation-template/`.
5. Run `python3 tools/validator/validate.py`.

See `docs/specifications/SKILL-AUTHORING-STANDARD.md`.

## Evaluation templates (`evaluation-template/`)

- `activation.json`: copy to `evals/activation/<skill-id>.json`. It needs at least 5 positive requests (2 or more explicit and 2 or more implicit) and at least 3 negative requests (1 or more owned by a neighbouring skill).
- `correctness.json`: copy to `evals/correctness/<skill-id>.json`. It needs normal, edge, and safety scenarios, each with binary rubric criteria.
- `result.json`: copy to `evals/results/<result-id>.json` **only after an evaluation has actually run**. Record what ran, including failures.

See `docs/specifications/EVALUATION-STANDARD.md`.

## Engineering templates (`engineering/`)

- `adr.md`: an Architecture Decision Record. Copy it to `docs/decisions/NNNN-title.md`.
- `rfc.md`: a Request for Comments for significant ecosystem changes.
