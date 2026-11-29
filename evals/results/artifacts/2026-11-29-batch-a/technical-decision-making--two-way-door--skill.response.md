**Use snake_case.**

This one is cheap to reverse, so it gets a short note rather than a full comparison or ADR. The endpoint is new and internal-only, it has no external contract, and renaming fields later only affects the few debug consumers you control.

**Decision note**

- **Question:** Which field-naming convention should the new internal debug endpoint use?
- **Reversibility:** Two-way door (cheap to undo). Nothing outside your team depends on it, and no stored data or public API is locked to its format.
- **Options:** (1) the status quo, snake_case, which matches every existing response; (2) camelCase.
- **Why snake_case:** Doing what the service already does needs no justification. camelCase would only be worth it if it met a need snake_case can't, and nothing you've described suggests one. Keeping one convention means:
  - your existing serializers, field-naming config, and any shared response helpers work unchanged
  - engineers and tools that read your other responses (jq snippets, log parsers, test helpers) don't need a special case
  - nobody has to remember that one endpoint is different
- **What camelCase would cost:** a second convention in one service, and possibly a per-endpoint serializer override. It gains nothing unless the main consumer is a JavaScript tool that strongly prefers camelCase, and even then the client can usually map the names.
- **Exit cost:** Low today. Renaming means updating the endpoint and whatever debug scripts or dashboards read it.
- **When to revisit:**
  - The endpoint becomes externally exposed or gets consumers outside your team. It would stop being cheap to undo, and the naming would become part of an API contract.
  - The service as a whole moves to a different convention. Then this endpoint should follow along.

**Assumption:** I'm relying on your statement that every existing response uses snake_case. I haven't seen the codebase. If there's a team or org-wide API style guide that says otherwise, it takes precedence over this.

**Needs approval:** Nothing beyond your normal code review. It's a low-stakes, reversible choice, so no ADR is needed. If your team logs small decisions somewhere, one line like "debug endpoint follows the service-wide snake_case convention" is enough.
