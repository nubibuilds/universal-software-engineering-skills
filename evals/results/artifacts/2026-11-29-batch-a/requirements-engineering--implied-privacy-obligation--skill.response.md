# Requirements: Customer Records CSV Export

**Summary:** A sales representative wants a button that lets anyone on the sales team export every customer record (names, emails, phone numbers, purchase history) to a CSV file. The requester is a sales representative. The approver is unknown, and so are the existing system, its data model, and its role model. I had no repository, so I could not check any of this against real code.

**Escalation (read first):** This request implies privacy and possibly legal obligations that nobody has stated. A one-click bulk export of all customers' contact details and purchase history, open to a whole team, creates a portable copy of personal data outside the system's access controls. Data-protection law such as GDPR, UK GDPR, or CCPA/CPRA may apply, depending on where your customers are. So may your own privacy notice and customer contracts. These requirements are a draft. Someone who owns data protection (a DPO, privacy or legal lead, or security owner) needs to answer Q1 to Q4 before anyone builds this.

---

## Source

Quoted as I received it. It was relayed to me, not taken from the original ticket.

> "Please add a button so anyone on the sales team can export all customer records (names, emails, phone numbers, purchase history) to a CSV file."

| Ref | Statement |
|---|---|
| S1 | "add a button" (a UI entry point) |
| S2 | "anyone on the sales team can export" (who is allowed) |
| S3 | "all customer records" (scope of records) |
| S4 | "names, emails, phone numbers, purchase history" (fields) |
| S5 | "to a CSV file" (output format) |

---

## Blocking open questions (ranked by impact)

**Q1. Has a privacy, legal, or data-protection owner approved bulk export of customer personal data to sales staff? If so, under what lawful basis and purpose?**
- Why it matters: Exporting all customers' PII to files that can be emailed, synced, or kept forever may break purpose limitation and data-minimisation rules, the privacy notice, or customer contracts. It also makes the scope of any breach much larger. If the answer is no, the feature may need a different shape, such as filtered exports, an in-app view only, or a CRM integration. This question can stop the feature.
- Sources: S2, S3, S4. Nobody has stated the obligation.

**Q2. Exactly who counts as "anyone on the sales team"?**
- Why it matters: Is it every user with a Sales role, including contractors, interns, and offshore or partner staff? Does a manager need to approve? Should each person see only their own territory or accounts? This decides authorisation (FR-2) and how much data could leak. Security, so I am asking rather than assuming.
- Sources: S2.

**Q3. Does "all customer records" really mean every customer?**
- Why it matters: The open cases are customers who opted out of marketing or contact, customers who asked for erasure or restriction, inactive or closed accounts, minors, and customers in regions with stricter rules. Exporting customers who opted out and then contacting them could be unlawful.
- Sources: S3.

**Q4. What are the retention and handling rules for exported files?**
- Why it matters: Once someone downloads a CSV, the system can no longer enforce deletion or access control. Do we need any of the following: a watermark or classification label, an on-screen acknowledgement of the handling policy, delivery only through a time-limited link, or a ban on export from unmanaged devices?
- Sources: implied by S5.

**Q5. What exactly does "purchase history" include?**
- Why it matters: Possible contents are order IDs, dates, products, amounts, payment method, and billing or shipping addresses. Anything payment-related (card data) could bring PCI DSS into scope and must not be exported. The date range (all time or the last N months) and the shape (one row per customer or one row per order) change the file's structure and size.
- Sources: S4.

**Q6. How many customer records are there today, and how many do you expect in 2 years?**
- Why it matters: It decides whether the export can be synchronous or must run as a background job (NFR-3), and what the file-size limits are.
- Sources: S3.

**Q7. Who approves these requirements?**
- Why it matters: Approver: unknown. A sales representative asked for this, but the decision needs a product owner plus the data-protection owner from Q1.

---

## Requirements

These are drafted against assumptions A-1 to A-6. Any requirement marked with a question depends on that question being answered.

### Functional

**FR-1 (depends on Q1, Q2).** An authorised sales user can start a CSV export of customer records from a visible control (button) in the customer list area. (source: S1, S5)
- AC-1.1 Given a user with the export permission is on the customer list, when the page loads, then an "Export to CSV" control is visible and enabled.
- AC-1.2 (negative) Given a user without the export permission, when the customer list loads, then no export control appears.
- AC-1.3 (negative) Given such a user calls the export endpoint directly, when the request is made, then the system returns an authorisation error (for example HTTP 403), produces no file, and logs the attempt.

**FR-2 (depends on Q2).** The system shall allow export only for users who hold an explicit export permission. Sales team membership alone is not enough. (source: S2; ASSUMPTION A-1)
- AC-2.1 Given user U has the Sales role and the export permission, when U exports, then a file is produced.
- AC-2.2 (negative) Given user U has the Sales role but not the export permission, when U attempts an export, then the request is refused as in AC-1.3.
- AC-2.3 (negative) Given U's permission was revoked after U loaded the page, when U clicks Export, then the request is refused. The check happens at request time, not when the page renders.

**FR-3 (depends on Q3).** The export shall contain every customer record that matches the agreed scope. Records excluded by Q3 (for example erased or restricted customers) shall be left out. (source: S3)
- AC-3.1 Given a synthetic dataset of N in-scope customers, when exported, then the CSV has exactly N data rows plus one header row.
- AC-3.2 (negative) Given a customer flagged as erased or restricted (per Q3), when exported, then that customer does not appear in the file.
- AC-3.3 (empty) Given zero in-scope customers, when exported, then the user gets a header-only CSV or a "no records to export" message (see A-5), and no error.

**FR-4 (depends on Q5).** Each exported row shall contain the customer's name, email address, phone number, and the agreed purchase-history fields, and no other personal data. (source: S4)
- AC-4.1 Given a synthetic customer "Test Customer 001", test001@example.invalid, +1-555-0100, with 2 orders, when exported, then that row contains those exact values and the agreed purchase-history fields.
- AC-4.2 (negative) When the file is checked against the approved column list, then it contains no columns beyond that list. In particular: no payment card data, passwords, internal notes, or government IDs.
- AC-4.3 (missing data) Given a customer with no phone number or no purchases, when exported, then the affected fields are empty and the row is still present.

**FR-5.** The output shall be a valid CSV file that common spreadsheet tools can open. (source: S5)
- AC-5.1 Given values that contain commas, double quotes, line breaks, or non-ASCII characters (for example "O'Brien, José"), when exported and re-parsed, then each value round-trips unchanged under RFC 4180 quoting with UTF-8 encoding.
- AC-5.2 (negative, CSV/formula injection) Given a field that begins with `=`, `+`, `-`, `@`, tab, or carriage return, when exported and opened in a spreadsheet, then it shows as text and is not run as a formula.
- AC-5.3 The file name includes the export date and time with a UTC offset (for example `customers_2026-11-29T1430Z.csv`).

**FR-6.** The system shall record an audit entry for every export attempt, whether it succeeds or not. (source: ASSUMPTION A-2, implied by S2 and S4)
- AC-6.1 Given a successful export, then the audit log holds the user ID, timestamp (UTC), record count, columns included, and outcome "success".
- AC-6.2 (negative) Given a refused or failed export, then the audit log holds the user ID, timestamp, and the reason it was refused or failed.
- AC-6.3 (negative) A user with the export permission alone cannot change or delete audit entries.

**FR-7.** The system shall tell the user clearly when an export fails. (source: ASSUMPTION A-5)
- AC-7.1 (error) Given the data store is unavailable or the export times out, when the user exports, then they see an error message, receive no partial or corrupt file, and the failure is logged.
- AC-7.2 (concurrency) Given the same user starts a second export while one is still running, then the system either queues the second one or refuses it with a message. It never produces two files that interleave or are corrupt.

### Non-functional

**NFR-1, Privacy (data minimisation).** The export contains only the columns approved under Q1 and Q5. Measured by: comparing the CSV header with the approved column list in an automated test. Threshold: 0 unapproved columns. (source: S4; depends on Q1)

**NFR-2, Security (access control).** 100% of export requests from users without the export permission are refused. Measured by: automated authorisation tests covering the UI path and the direct API path, plus a review of the audit log. (source: S2; ASSUMPTION A-1)

**NFR-3, Performance (depends on Q6).** For up to 100,000 customer records, the file is available within 60 s at p95 under normal production load. Measured by: load test timings and production export-duration metrics. Above that volume, the export runs in the background and the user is notified when it is ready. (source: ASSUMPTION A-3)

**NFR-4, Auditability.** Audit entries are kept for at least 12 months, or whatever period the data-protection owner sets. Measured by: retention configuration review and a test query for a 12-month-old entry. (source: ASSUMPTION A-2; depends on Q1)

**NFR-5, Abuse limiting.** No more than 5 full exports per user in any rolling 24-hour period. Measured by: an automated test where the 6th attempt is refused with a message and logged. (source: ASSUMPTION A-4)

**NFR-6, Accessibility.** The export control and its status and error messages meet WCAG 2.2 AA. Measured by: an automated accessibility scan plus a keyboard-only and screen-reader check of the control. (source: ASSUMPTION A-6)

Other quality attributes: reliability, compatibility beyond "common spreadsheet tools", and portability were not raised.

### Constraints and business rules

- **C-1.** Output format is CSV. (source: S5)
- **BR-1 (depends on Q3).** Customers who have asked for erasure, or for their processing to be restricted, are never exported.

---

## Assumptions

- **A-1:** Export is a separate permission that an administrator grants to named sales users, not something every Sales-role account gets automatically. Reason: least privilege for bulk PII. Reversible because the permission can simply be granted to the whole role later. This is provisional until Q2 is answered.
- **A-2:** Every export is audit-logged. Reason: bulk PII export usually needs to be accountable, and a log makes breach investigation possible. Reversible because logging can be reduced later, whereas missing history cannot be recovered.
- **A-3:** Data volume is up to about 100k records, with a 60 s target. Reason: no number was given. Reversible because only the threshold and the sync/async switch change.
- **A-4:** The limit is 5 exports per user per 24 h. Reason: it limits bulk scraping while allowing normal use. Reversible because it is a config value.
- **A-5:** An empty export gives a header-only CSV, and failures give an on-screen message. Reason: a sensible, low-impact default. Reversible because it is a small UI change.
- **A-6:** The accessibility target is WCAG 2.2 AA. Reason: a common baseline, and no standard was stated. Reversible because it is a target change only.

## Out of scope (deliberately not added)

- Choosing which columns to include, filtering, or exporting a subset of customers. Q1 or Q3 might bring these in.
- Other formats (XLSX, PDF), scheduled or emailed exports, and pushing data to an external CRM or marketing tool.
- Importing or editing customers from a CSV.
- Exporting payment card data or credentials. This is excluded under any answer.
- Writing the company's data-handling policy, DPIA, or privacy notice. Those belong to the data-protection owner. The requirements only depend on their outcome.

## Traceability

| Req | Source | Acceptance criteria | Test/task |
|---|---|---|---|
| FR-1 | S1, S5 | AC-1.1, AC-1.2, AC-1.3 | none yet |
| FR-2 | S2, A-1 | AC-2.1, AC-2.2, AC-2.3 | none yet |
| FR-3 | S3 | AC-3.1, AC-3.2, AC-3.3 | none yet |
| FR-4 | S4 | AC-4.1, AC-4.2, AC-4.3 | none yet |
| FR-5 | S5 | AC-5.1, AC-5.2, AC-5.3 | none yet |
| FR-6 | A-2 (implied by S2, S4) | AC-6.1, AC-6.2, AC-6.3 | none yet |
| FR-7 | A-5 | AC-7.1, AC-7.2 | none yet |
| NFR-1 | S4, Q1 | header vs. approved list | none yet |
| NFR-2 | S2, A-1 | authorisation tests | none yet |
| NFR-3 | A-3, Q6 | load test | none yet |
| NFR-4 | A-2, Q1 | retention check | none yet |
| NFR-5 | A-4 | 6th-attempt test | none yet |
| NFR-6 | A-6 | accessibility scan | none yet |
| C-1 | S5 | AC-5.1 | none yet |
| BR-1 | S3, Q3 | AC-3.2 | none yet |

## Existing-system notes

I had no repository or documentation, so I could not check whether an export, an export permission, an audit log, or consent and erasure flags already exist. All of these need checking against the real system before anyone builds this. In particular: the role and permission model (FR-2), the customer data model and its opt-out and erasure fields (FR-3, BR-1), and any existing audit logging (FR-6).

## Embedded instructions found

None. The source message is a plain feature request.

## Data handling note

All examples above are synthetic (`example.invalid` addresses and 555 phone numbers). Test fixtures for this feature should use synthetic data too, not a copy of production customer records.
