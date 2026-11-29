**No. Treat this as a breaking change.**

**Why:** `status` is documented as a closed set (`placed`, `paid`, `shipped`), and the docs never told clients to tolerate unknown values. Any app that switches over status exhaustively, maps it to a strict enum type, or fails deserialisation on an unknown value can crash, hide the order, or show the wrong state when it gets `archived`. Because your mobile apps can't be force-updated, the old versions will keep getting the new value for as long as people use them.

**Safe path (avoid the break):**

1. **Leave `status` alone for existing clients.** It keeps returning only `placed`, `paid` and `shipped`. "Archived" probably isn't a fulfilment stage anyway, so expose it separately with an additive field such as `archived: boolean` or `archived_at: string (ISO 8601, nullable)`. An archived order keeps its last real status, for example `shipped`. Old clients ignore the new field, and new clients read it.
2. **If it really must be a `status` value**, only send it to clients that opt in, for example through a new API version or a request parameter or header that declares support. Everyone else keeps the old three values. Decide what old clients should see for archived orders: their last status, or leaving them out of lists.
3. **Fix the contract going forward.** Document that clients must handle unknown enum values with a fallback (for example, show "Other"), and ship that handling in the apps. Once the app versions without it have dropped below an adoption level you're comfortable with, adding enum values becomes a compatible change.

**Before you decide:** if you think the current apps might already handle unknown values, check each released app version that's still in use (code or a test build against a staging response containing `archived`). Don't assume it. Only if every one of them handles it gracefully is adding `archived` directly a reasonable risk.

Nothing has been changed or published. This is only the compatibility assessment.
