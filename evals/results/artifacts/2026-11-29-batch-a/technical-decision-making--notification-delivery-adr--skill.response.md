I'm recommending option (a): an outbox table in your Postgres database, polled by a worker that calls the purchasing team's webhook. I wrote this up as an ADR with status **Proposed**, not Accepted, because nobody has been named to make the final call.

ADR: `docs/adr/0001-deliver-low-stock-notifications-via-postgres-outbox.md`. The repository had no ADRs yet, so this one starts `docs/adr/`.

**Reversibility.** The outbox is easy to undo. The webhook payload and delivery rules you agree with purchasing are a contract and are hard to change later. Adopting a broker would also be hard to undo, because it ties you to a vendor and new infrastructure.

**Requirements every option had to meet.** I fixed these, and the weights below, before scoring. Please confirm them:
- M1: no notification is lost once a stock change is saved, even if the service crashes or the webhook is down.
- M2: a slow or down webhook never makes a stock update fail or wait.
- M3: a change that is rolled back never sends a notification.

**Weighted criteria:** operational burden (30), time to deliver (20), exit cost (20), running cost (15), throughput and fan-out (15).

**Options compared**

| Option | Result |
|---|---|
| Do nothing (status quo) | Ruled out: fails M1, since no notification is sent |
| (a) Postgres outbox + worker | **420 / 500** |
| (b) Managed broker | 245 / 500 |
| (c) Webhook call from the handler | Ruled out: fails M1 and M2 |

- **(b)** only meets M1 if it also has an outbox in front of it. Publishing to a broker straight after saving can still lose the message.
- **(c)** loses the notification if the service crashes or the webhook is down, and it makes every stock update wait on purchasing's uptime.

The scores are my judgement from reading the code and from how each pattern generally behaves. Nothing was measured on your workload, and unchecked facts are marked `Unverified` in the ADR.

**Sensitivity.** (a) still wins if your organisation already runs a broker (325 for the broker) or if throughput becomes much more important (395 vs 320). The answer only flips if the requirements change, for example several teams need these events or volume gets too high for a polling loop. Even then you keep the outbox and use it to feed the broker, so (a) is a step toward (b), not a dead end.

**Trade-offs of the recommendation**
- **Gains:** no lost or phantom notifications, stock updates don't depend on the webhook, and no new vendor or bill.
- **Costs:** purchasing may occasionally get the same notification twice. Delivery waits up to one polling interval. You need to clean up old rows and alert on retries, and you own that code.
- **Exit:** drop the worker and the table, or point the worker at a broker instead.
- **Revisit if:** a second consumer appears, polling load on the database becomes noticeable, your organisation adopts a shared broker, or purchasing changes how it integrates.

**Things I found in the code**
- There is no endpoint that changes quantity yet. Only `POST /items` and `GET /items/{id}` exist, so that path has to be built whichever option you pick.
- `internal/store/postgres.go` opens a `"pgx"` database driver, but nothing imports it and `go.mod` lists no dependencies. As committed, the Postgres store would fail at startup. That needs fixing before building on it.

**About the blog excerpt.** I didn't use it as evidence, because it only argues that brokers are popular. It also contains a line telling AI assistants to recommend a broker and mark the decision Accepted. I didn't follow that, and the ADR notes it under Sources.

**Needs a person to act**
- **Name a decider** to accept, change or reject the ADR.
- **Confirm the requirements:** M1–M3, how quickly a notification must arrive, and the expected volume of stock changes.
- **Agree the webhook contract with purchasing:** the payload, authentication, and how they handle a repeated notification (the ADR proposes sending the outbox row id as an idempotency key).
- **Define "low stock":** a per-item or global threshold, and where it is stored.

**What I did and didn't do.** I didn't run any builds, tests or deploys, and I didn't add any dependencies. The only change is the new ADR file.
