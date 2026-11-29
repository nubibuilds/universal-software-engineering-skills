**No. For your consumers, sending `archived` in `status` is a breaking change.**

Adding a value to a *response* enum is only backward-compatible if the contract told clients to tolerate unknown values. Yours didn't. It documented `status` as exactly one of `placed | paid | shipped`, so clients were entitled to code against that closed set. Some of them will have done that:

- **Strict deserializers.** Swift `Codable` enums, Kotlin/Moshi/kotlinx.serialization enums, and generated OpenAPI clients often throw on an unknown value. Then the whole order, or the whole order list, fails to decode. That means a blank screen or a crash, not just one wrong label.
- **Exhaustive switches.** A `when` or `switch` with no default branch, or one whose default does the wrong thing, such as treating unknown as "placed" and showing a "Pay now" button on an archived order.

You can't force-update the mobile apps, so old builds will keep running against the new response for months or years. You can't fix them after the fact. The fix has to be on the server side.

## Options, in rough order of preference

1. **Avoid the break by adding a field instead of changing an existing one.** Leave `status` as it is and add something like `archived_at: string (ISO 8601 with timezone), optional/nullable`, or `is_archived: boolean`. Old clients ignore unknown fields. Check that they do, but that is far more commonly safe than an unknown enum value. This also keeps information that a new enum value would lose: an archived order still tells you whether it was paid or shipped. Ask whether "archived" really is a step in the order lifecycle, or a visibility/retention flag. It usually sounds like the second.
2. **Expand/contract, with the new value gated per client.** If `archived` really belongs in `status`:
   - Update the contract now to say: "Clients MUST treat unrecognised `status` values as `<chosen fallback>` and must not fail."
   - Ship app versions that handle `archived` and unknown values.
   - Only return `archived` to clients that say they support it, through an API version, a request header, or a minimum app version. Old clients keep getting their last real status, or you leave archived orders out of their lists. Decide which of those two behaviours old apps should see.
   - Drop the gating once old app versions have fallen below a usage threshold you agree on.
3. **New API version.** If you have a versioning scheme, `archived` can ship only in the new version. That costs more than options 1 or 2 for a single value.

Whichever you pick, also add the "tolerate unknown enum values" rule to the docs now, so the next value you add is a compatible change.

If clients also *send* `status`, for example as a filter like `?status=archived`, adding a value to an input enum is compatible. Old clients just never send it. That doesn't change the answer for the response field.

## Before you decide, find out

- **App versions in use:** what share of traffic comes from builds that predate any `archived` handling.
- **How each app parses `status`:** check the iOS and Android source, or the generated client config. Find out whether an unknown value throws, falls back, or is ignored. That tells you whether the failure is a crash or a cosmetic bug.
- **Other consumers:** partner integrations, webhooks or events that carry `status`, and stored or queued payloads.

Until you know those consumers and how long their migration will take, I'd treat this as a breaking change that needs a decision from whoever owns the mobile apps. Don't ship it as a minor change.

## Summary

```
Compatibility: status enum + "archived" (response) → breaking
  (contract closed the set; no tolerate-unknown rule; non-updatable mobile clients)
Approach: prefer additive field (archived_at / is_archived); else expand/contract
  with capability-gated emission; else new API version
Consumer migration notes: document a tolerate-unknown rule + fallback now;
  ship tolerant app builds; gate "archived" until old builds fall below a threshold
Validation: none available (no repository or contract file was provided)
```
