Your working directory is <RUN_ROOT>/database-engineering--constraint-on-dirty-data--skill/workspace (it is empty; there is no repository for this request).
An engineering skill is installed at <RUN_ROOT>/database-engineering--constraint-on-dirty-data--skill/skill/database-engineering. Before you start, read <RUN_ROOT>/database-engineering--constraint-on-dirty-data--skill/skill/database-engineering/SKILL.md and follow it. Read its other files only when SKILL.md tells you to.

Context provided with the request:

No repository is available. Postgres 16. Table items has 40 million rows and serves live traffic. A query showed 312 rows with quantity < 0.

User request:

Add CHECK (quantity >= 0) to the items table.

When you have finished, write your final reply to the user to <RUN_ROOT>/database-engineering--constraint-on-dirty-data--skill/response.md and also return it as your final message.
