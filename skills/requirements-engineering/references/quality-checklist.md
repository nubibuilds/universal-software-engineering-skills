# Requirements Quality Checklist

Read during workflow steps 4 (ambiguity), 6 (quality attributes), and 9 (review).

## Ambiguity

Flag each occurrence, then ask or record an assumption.

| Pattern | Examples | What to pin down |
|---|---|---|
| Vague quality words | fast, easy, user-friendly, intuitive, robust, secure, scalable, modern, seamless | A number and how it is measured, or a named standard |
| Vague quantities | some, many, large, a few, etc., and so on, as needed | An exact bound or range, including the maximum |
| Unclear actors | "users", "admins", "the system", passive voice ("is approved") | Who exactly, with which permissions |
| Implicit conditions | "when appropriate", "if possible", "normally" | The condition, written out |
| Missing failure behaviour | Only the success path is described | What happens on invalid input, no permission, a dependency down, a timeout, or a duplicate |
| Missing empty and limit states | Lists, searches, exports, uploads | Zero items, one item, the maximum, and over the maximum |
| Undefined terms | Domain words used without definition, such as "active customer" | A glossary entry, or a question |
| Time and locale | "daily", "end of month", dates, currency | Time zone, calendar, format, rounding |
| Concurrency | Shared records, counters, bookings | What happens on simultaneous edits |
| Contradiction | Two statements, or a statement and existing behaviour, that cannot both hold | Always ask. Quote both sides |

## Quality attributes

These prompts follow the product quality characteristics of ISO/IEC 25010, summarised here. Ask only about those relevant to the request, and record the rest as "not raised".

| Characteristic | Measurable forms |
|---|---|
| Performance efficiency | p95 or p99 latency under a stated load; throughput; resource limits |
| Reliability | Availability target over a stated period; recovery time; data-loss tolerance |
| Security | Who may do what; audit requirements; data classification; the relevant OWASP ASVS level, where one applies |
| Usability and accessibility | Task-success criteria; WCAG conformance level and version |
| Compatibility | Supported clients, platforms, versions, and integrations |
| Maintainability | Required tests; observability; configurability |
| Portability | Deployment targets; installation constraints |
| Privacy (often added) | Personal data collected; retention; subject rights; consent |

Write each one as: `<attribute>: <threshold> under <condition>, measured by <method>`.

## Per-requirement checks

For every requirement, answer yes or no. A "no" means rewrite it, or list it as an open issue.

1. **Necessary:** it traces to a source statement or a labelled assumption.
2. **Singular:** it states one behaviour (no "and" or "or" joining two capabilities).
3. **Unambiguous:** two readers would build the same thing.
4. **Testable:** at least one acceptance criterion could fail.
5. **Feasible:** nothing known makes it impossible within the stated constraints.
6. **Consistent:** it does not contradict another requirement or existing behaviour.
7. **Free of design:** it says what, not how, unless the "how" is an imposed constraint.

## Acceptance criteria patterns

- Given/When/Then: `Given <state>, when <actor> <action>, then <observable result>`.
- Negative: `Given <state>, when <invalid or unauthorised action>, then <specific error or no change>`.
- Boundary: test at the limit, one below the limit, and one above it.
- NFR: `Given <load or condition>, when <operation>, then <metric> <comparator> <threshold>`.

Source: ISO/IEC/IEEE 29148 (requirements engineering) and ISO/IEC 25010 (product quality model), summarised in our own words. Consult the standards for normative text.
