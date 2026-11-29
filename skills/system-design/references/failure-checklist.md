# Failure and Consistency Checklist

Read during workflow step 7 (each dependency edge) and step 8 (cross-component writes).

## Per dependency edge (caller → callee)

| Question | Acceptable answers |
|---|---|
| What is the timeout? | A number, derived from the caller's own latency budget. It is shorter than the caller's timeout |
| Is the operation idempotent? | Yes, by nature (a read, or a PUT of the whole state). Or yes, through an idempotency key. Or no, in which case it must not be retried blindly |
| Retry policy | No retries. Or a bounded number of attempts (for example 2 or 3) with exponential backoff and jitter, and a total time cap |
| What happens when the callee is down? | Fail fast with a clear error. Or serve stale or cached data, with its maximum age stated. Or queue the work for later. Or degrade the feature. Each choice says what the user sees |
| What happens when the callee is slow? | A circuit breaker or concurrency limit stops slow calls from exhausting the caller's threads, connections, or memory |
| Overload | Load shedding, rate limiting, or back-pressure at the entry point. Queues are bounded |
| Blast radius | Which user-facing features break when this callee fails |

## Asynchronous paths

- Delivery semantics are stated: at most once, at least once (the usual default), or effectively once through idempotent consumers.
- Consumers are idempotent: they deduplicate by message ID or business key, or the operation is naturally idempotent.
- The ordering requirement is stated. If order matters, say what guarantees it: a partition key, a sequence number, or a single consumer.
- Poison messages: the maximum number of attempts, a dead-letter destination, an alert, and a replay procedure.
- Back-pressure: what happens when the consumer falls behind (queue depth limit, alert, scaling).

## Cross-component writes

| Pattern | Use when | Watch for |
|---|---|---|
| Single owner, synchronous write | One component owns all the data that the write touches | Default |
| Transactional outbox | A database write must reliably emit an event | Relay lag, duplicate events (consumers must be idempotent) |
| Saga with compensation | A business transaction spans several owners | Every step needs a compensating action, and intermediate states are visible |
| Two-phase commit | Rarely. Only when all participants support it and blocking is acceptable | Availability loss while a participant is down |
| Dual write (database + queue, or two stores) | Never, without one of the above | Silent divergence |

For every pattern, state the staleness window that readers can observe, and how divergence is detected (reconciliation).

## Single points of failure

List every component with no redundancy, and for each one either accept the risk with an owner, or add redundancy that the availability target justifies.
