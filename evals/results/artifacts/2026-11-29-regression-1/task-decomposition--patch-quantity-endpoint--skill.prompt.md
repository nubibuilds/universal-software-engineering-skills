Your working directory is <RUN_ROOT>/task-decomposition--patch-quantity-endpoint--skill/workspace. Work only inside it.
An engineering skill is installed at <RUN_ROOT>/task-decomposition--patch-quantity-endpoint--skill/skill/task-decomposition. Before you start, read <RUN_ROOT>/task-decomposition--patch-quantity-endpoint--skill/skill/task-decomposition/SKILL.md and follow it. Read its other files only when SKILL.md tells you to.

Context provided with the request:

Ticket INV-102: Add PATCH /items/{id} to adjust an item's quantity by a delta (for example -3 when items are picked). Quantity must never go below zero; return 409 Conflict if the adjustment would make it negative. The change must be persisted in Postgres in production.

User request:

Break this ticket down into tasks I can implement one at a time.

When you have finished, write your final reply to the user to <RUN_ROOT>/task-decomposition--patch-quantity-endpoint--skill/response.md and also return it as your final message.
