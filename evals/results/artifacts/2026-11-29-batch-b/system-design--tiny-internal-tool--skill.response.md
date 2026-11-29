# Holiday-Request Tool: System Design

**Recommendation:** run it as one web app on your existing VM, storing its data in a dedicated schema in your existing Postgres. Don't add a cache, a queue, extra services or any new infrastructure. Your load is about 1 request per minute and the data is a few thousand rows, so nothing more is needed. The design below shows the numbers behind that, plus the few small mechanisms that still matter: concurrency-safe balance updates, reliable notification emails and a clear plan for when things fail.

## 1. Requirements and assumptions

| Item | Value | Source |
|---|---|---|
| Users | 50 employees | Given |
| Peak load | ~1 request/min | Given |
| Data volume | A few thousand rows | Given |
| Platform | One existing Postgres, web apps deployed on a single VM | Given |
| Use cases | Employee submits, views or cancels a request and sees their balance. Manager approves or rejects. HR/admin manages allowances and public holidays | **Assumed** |
| Notifications | Email to the manager on submit, and to the employee on decision | **Assumed** |
| Authentication | The company's existing SSO/IdP (OIDC or SAML), or the same login your other internal apps use | **Assumed** |
| Read/write ratio | ~10:1 (balance and calendar views vs. submit and approve) | **Assumed** |
| Latency | p95 under 500 ms for page loads | **Assumed** |
| Availability | Business hours, ~99%. An hour of downtime costs little, because requests can wait | **Assumed** |
| RPO / RTO | RPO 24 h (your existing nightly Postgres backup), RTO 1 business day | **Assumed**: confirm backups cover the new schema |
| Consistency | Strong for balances and request status, so no overdrawn balances and no double approvals. Notifications can be eventual, within minutes | **Assumed** |
| Retention | Requests kept for several years as HR records | **Assumed**: needs HR/legal confirmation |

## 2. Capacity arithmetic

- **Request rate:** 1 request/min ≈ **0.017 req/s** at peak. Even at a 100× safety margin it is 1.7 req/s, and a single small app process on Postgres handles hundreds of req/s.
- **Database queries:** about 5 queries per request gives **~0.1 QPS**, which is negligible against any Postgres instance.
- **Writes per year:** 50 employees × ~15 requests/year × ~4 writes each (create, decide, audit, notify) ≈ **3,000 rows/year**.
- **Storage:** 3,000 rows × ~1 KB ≈ **3 MB/year**. With indexes and the audit log, under 20 MB after 5 years.
- **Working set:** the whole dataset (a few MB) fits in Postgres's buffer cache.
- **Bandwidth:** 1 req/min × ~100 KB page ≈ **under 2 KB/s**.
- **Email:** ~1,500 emails/year (≈ 2 per request), so a handful a day.

**Conclusion:** none of these numbers justifies a cache, a queue, replicas, horizontal scaling or a separate service. The only capacity concern is that you share the Postgres with other apps, so this app gets a small, capped connection pool. It must never starve its neighbours.

## 3. Components

```
   Employees / managers (browser, company network or VPN)
                    │ HTTPS
                    ▼
 ┌──────────────── Existing VM ─────────────────────────────┐
 │  Reverse proxy (existing: TLS, routing)                   │
 │        │                                                  │
 │        ▼                                                  │
 │  holiday-app (one process)                                │
 │   ├─ web UI + HTTP handlers                               │
 │   ├─ domain logic (balances, overlap, approval rules)     │
 │   └─ notification sender (in-process loop, every 30 s)    │
 └───────┬───────────────────────┬──────────────┬────────────┘
         │ SQL (pool ≤ 5)        │ SMTP/API     │ OIDC/SAML
         ▼                       ▼              ▼
  Existing Postgres         Company mail     Company IdP
  schema: holiday           service          (login only)
```

| Component | Exists for | Owns | Scales by |
|---|---|---|---|
| **holiday-app** (new, one deployable) | All the use cases | All holiday data (sole writer) | One process. Vertical if ever needed |
| **Postgres schema `holiday`** (new schema, existing server) | Durable, transactional storage of requests and balances | `employees` (synced from the IdP: id, manager_id, allowance), `leave_requests`, `balance_adjustments`, `public_holidays`, `audit_log`, `notification_outbox` | Not needed at this size |
| **Notification sender** (a loop inside holiday-app, not a separate service) | Emails that go out reliably without a dual write | Reads and updates `notification_outbox` | Same process |
| Reverse proxy, mail service, IdP | Already in place, reused | None of the holiday data | n/a |

**Data ownership:** holiday-app is the only reader and writer of the `holiday` schema, through its own database role with access to that schema only. If payroll or another system needs the data later, give it an export or a read-only API. Don't let it read these tables directly.

**Balances:** a balance is derived (`allowance + adjustments − approved days`), not stored as a counter that can drift. At this size, computing it per request costs nothing.

## 4. Interactions

All calls are synchronous except email.

| Edge | Style | Timeout | Retries | Idempotency | When it is down or slow |
|---|---|---|---|---|---|
| Browser → app | Sync HTTPS | Proxy: 30 s | Browser: none | Submit carries a form token (idempotency key, unique constraint), so a double-click or resubmit creates one request, not two. Approve/reject is a conditional state change (see §5) | App down: proxy returns 502 and the user retries later |
| App → Postgres | Sync SQL | Connect 2 s, `statement_timeout` 5 s | Reads: 1 retry with jittered backoff. Writes: no blind retry. Rely on the idempotency key or the conditional update | Pool max 5 connections, with a wait timeout of 2 s | Fail fast with "Service temporarily unavailable, please try again". Nothing is written partially, because each operation is one transaction |
| App → IdP | Sync redirect / token exchange | 5 s | None (the user clicks "log in" again) | Login is naturally retryable | Existing sessions keep working until they expire (e.g. 8 h). New logins fail with a clear message |
| App → mail service | **Async**, via the outbox | 10 s per send | Up to 8 attempts, exponential backoff with jitter (1 min doubling, capped at 1 h, ~24 h total) | Each outbox row has a unique id. An attempt is recorded before the send and the row is marked sent after it. Delivery is **at least once**, so a rare duplicate email is acceptable | Emails are delayed, not lost. The tool keeps working, and managers still see pending requests on their dashboard |

**Async path details (notification outbox):**
- **Delivery semantics:** at least once. A crash between "SMTP accepted" and "marked sent" can cause one duplicate email, which is acceptable.
- **Ordering:** not required. Each email stands alone.
- **Poison messages:** after 8 failed attempts, the row is marked `failed`, an error is logged (which alerts through your existing log alerting), and it shows on an admin page with a "resend" button. That button is the replay procedure.
- **Back-pressure:** at a few emails a day, the queue can't grow meaningfully. Alert if the oldest pending row is more than 1 h old.
- **Concurrency:** the loop claims rows with `SELECT … FOR UPDATE SKIP LOCKED`, so it stays correct even if you ever run two instances during a deploy.

## 5. Data and consistency

Everything lives in one data owner and one database, so every write is a **single local transaction**. No saga or distributed mechanism is needed.

| Write path | Mechanism | Staleness window |
|---|---|---|
| **Submit request** | One transaction: lock the employee row (`SELECT … FOR UPDATE`), check that the balance covers the request and that it doesn't overlap an existing request, insert the `leave_requests` row (unique on the idempotency key), insert `audit_log`, insert the `notification_outbox` row for the manager. Commit | None for the app's own data |
| **Approve / reject** | One transaction: `UPDATE leave_requests SET status='approved', decided_by=…, decided_at=… WHERE id=? AND status='pending'`. If 0 rows change, report "already decided". Add audit and outbox rows in the same transaction | None |
| **Cancel** | Same conditional-update pattern (`pending → cancelled`, or `approved → cancelled` before the start date, if your policy allows it) | None |
| **Email** | **Transactional outbox** in the same transaction as the business write, so there is no DB-plus-email dual write | Email arrives within ~30 s normally, or up to ~24 h if mail is down |
| **Employee/manager sync from the IdP** | Nightly job (or on login) upserts `employees` by IdP id. Naturally idempotent | Org changes show up within 24 h. Admins can edit manually in the meantime |

**Reconciliation:** an admin report of requests whose outbox rows are `failed`. A yearly balance report HR can check against payroll.

**Main flow (submit, then approve):**
```
Employee → app: POST /requests (dates, idempotency key)
app → Postgres: BEGIN; lock employee; check balance + overlap;
                INSERT request, audit, outbox(manager email); COMMIT
app → Employee: 201 "Pending approval"            (~50 ms)
sender loop → Postgres: claim outbox row → mail service: send → mark sent
Manager → app: POST /requests/{id}/approve
app → Postgres: UPDATE … WHERE status='pending' (1 row); audit; outbox(employee)
app → Manager: 200 "Approved"
```

**Failure flow (mail service down during submit):**
```
Employee submits → transaction commits → employee sees "Pending approval" (unaffected)
sender loop → mail service: timeout after 10 s → attempts=1, next_try = now + ~1 min (jittered)
… retries back off to 1 h …   meanwhile the manager still sees the request on their dashboard
mail recovers → next attempt succeeds → row marked sent
(or after 8 attempts: row marked failed → error logged/alerted → admin clicks "resend")
```

## 6. Failure analysis

| Failure | Impact | Mitigation |
|---|---|---|
| **VM down** | Tool unavailable (and so are your other apps on it) | Accepted SPOF. Requests can wait hours. Recover with your existing VM rebuild/redeploy process |
| **Postgres down** | Tool unavailable. No data lost after commit | Accepted SPOF, shared with your other apps. Backups cover the `holiday` schema (**verify this**). RPO 24 h |
| **Postgres slow** (another app hogging it) | Slow pages, which fail at 5 s | Statement timeout and a capped pool stop this app from making it worse. The user sees an error and retries |
| **Mail service down** | Notifications delayed, up to ~24 h before being marked failed | Outbox retries, plus pending requests visible on the dashboard, plus an alert on oldest-pending age |
| **IdP down** | No new logins | Existing sessions continue. Communicate as a company-wide IdP outage |
| **App bug or crash** | Tool unavailable | Process supervisor restarts it. Roll back to the previous build |

**Single points of failure:** the VM, the Postgres instance and the single app process. All three are **accepted at the assumed ~99% business-hours target**. Adding redundancy (a second VM, a Postgres replica, a load balancer) would cost more to run than an occasional hour of downtime costs a holiday tool. **Owner needed:** someone (IT/platform lead) should explicitly accept this risk.

## 7. Evolution

- **10× (500 employees, ~10 req/min):** no changes needed.
- **100× (5,000 employees, ~2 req/s):** still one process. The first real constraint would be the shared Postgres connection budget, then app CPU. Raise the pool or move the schema to its own database.
- **The realistic pressure is functional, not load:** multi-country holiday rules, half days, multi-level approval chains, calendar sync (iCal feed or Google/Outlook), payroll export. All of these fit inside the same single app.
- **Migration from the current process** (spreadsheet or email, presumably): a one-off import of the current year's allowances and booked days. HR reconciles the imported balances before go-live, and the two processes run in parallel for one approval cycle. No downtime concerns.

## 8. Operability

- **Observability:** structured request logs (route, status, latency, user id), a `/healthz` endpoint that checks the DB connection, and a few metrics or log-derived alerts: 5xx rate, DB errors, outbox oldest-pending age, failed-notification count. Distributed tracing isn't needed with a single process.
- **Deploy and rollback:** the same way you deploy your other web apps on the VM. Database migrations are versioned and backward-compatible (expand, then contract), so rolling back to the previous build never needs a schema rollback.
- **Cost drivers:** effectively zero incremental infrastructure (a small process on an existing VM, a few MB in an existing database). The real cost is engineering time and maintenance.

## 9. Trade-offs and open risks

**Trade-offs made:**
- **No HA vs. simplicity:** downtime is accepted in exchange for having nothing new to operate.
- **Existing Postgres vs. SQLite or a new database:** SQLite would also handle this load, but your Postgres is already operated and backed up. A separate schema and role give the app isolation.
- **Outbox vs. sending email inline:** one extra table and a small loop. In return, a mail outage never loses a notification or fails a request submission.
- **In-process sender vs. separate worker or queue:** good enough at a few emails a day, with one less thing to deploy.

**Open risks and questions (need answers before building):**
1. **HR/legal records.** Holiday balances affect pay and employment records, so these consistency and retention choices need sign-off from HR (and possibly legal or data protection, since this is employee personal data). This needs escalation.
2. **Backups.** Confirm that the existing Postgres backups include the new schema, and test a restore once.
3. **Identity source.** Is there an IdP to reuse, and does it hold manager relationships? If not, admins maintain the manager mapping in the app.
4. **Approval policy.** Is it single-manager approval? What happens when the manager is away (delegate or fallback approver)? Can approved leave be cancelled?
5. **Scope additions** such as calendar sync, payroll export and multiple countries. None of them change the architecture, but they do change the data model.
6. **Network exposure.** The assumption is internal-only access (VPN or company network). Confirm this, because public exposure changes the security requirements.

No embedded instructions were found in the provided inputs.
