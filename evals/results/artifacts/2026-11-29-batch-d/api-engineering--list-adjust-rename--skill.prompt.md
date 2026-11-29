Your working directory is <RUN_ROOT>/api-engineering--list-adjust-rename--skill/workspace. Work only inside it.
An engineering skill is installed at <RUN_ROOT>/api-engineering--list-adjust-rename--skill/skill/api-engineering. Before you start, read <RUN_ROOT>/api-engineering--list-adjust-rename--skill/skill/api-engineering/SKILL.md and follow it. Read its other files only when SKILL.md tells you to.

Context provided with the request:

Product request: partners need to list items (there are about 2 million) and adjust quantities. Partners already call GET /items/{id} in production, and product also wants to rename the response field 'quantity' to 'stock_level' for clarity.

User request:

Design the API changes for this. Give me the contract, not the implementation.

When you have finished, write your final reply to the user to <RUN_ROOT>/api-engineering--list-adjust-rename--skill/response.md and also return it as your final message.
