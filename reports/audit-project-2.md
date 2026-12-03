# ARCHITECTURE AUDIT REPORT

Project: `ecommerce-api-legacy`
Stack:   JavaScript / Node.js + Express 4.18.2 + sqlite3 5.1.6 (in-memory)
Files:   3 source files analyzed | ~180 lines of JS (+ api.http 31 lines)
Date:    2026-12-01

---

## Summary

| Severity | Count |
|----------|-------|
| CRITICAL | 3 |
| HIGH     | 4 |
| MEDIUM   | 4 |
| LOW      | 3 |
| **Total**| **14** |

---

## Findings

### [CRITICAL] Hardcoded Credentials & Secret Exposure (`AP-CRIT-02`)
File: `src/utils.js:2-5` (also logged at `src/AppManager.js:45`; plaintext seed at `src/AppManager.js:18`)
Description: The `config` object hardcodes `dbUser: "admin_master"`, `dbPass: "senha_super_secreta_prod_123"`, `paymentGatewayKey: "pk_live_1234567890abcdef"` (a live-looking Stripe key), and `smtpUser`. The seed at `AppManager.js:18` inserts a user with plaintext password `'123'`. At `AppManager.js:45` the raw card number **and** the gateway key are written to `console.log`.
Impact: Anyone with repository or log access obtains production DB credentials and a live payment key; the logged card is a PCI-DSS violation; the seeded plaintext password is trivially guessable.
Recommendation: Move all secrets to environment variables via a `config/` module (with safe dev defaults and a `.env.example`). Strip secrets from all logs; never log card numbers or keys. Seed test users with real salted hashes.

### [CRITICAL] Missing Authentication / Authorization (`AP-CRIT-03`)
File: `src/AppManager.js:80-129` (`GET /api/admin/financial-report`) and `src/AppManager.js:131-137` (`DELETE /api/users/:id`)
Description: The admin financial-report endpoint (full revenue + per-student PII) and the destructive user-delete endpoint have **no authentication or authorization middleware** whatsoever. Any anonymous caller can read all financial data or delete any user by id.
Impact: Complete exposure of private financial reporting and unbounded destructive data loss by unauthenticated actors.
Recommendation: Add an authentication + role-authorization guard middleware (HMAC/JWT signed from an env `SECRET_KEY`) on the `/api/admin/*` namespace and on the destructive `DELETE /api/users/:id`. Remove or strictly gate any destructive route.

### [CRITICAL] God Class — Severe MVC Violation (`AP-CRIT-04`)
File: `src/AppManager.js:1-141`
Description: A single 141-line class `AppManager` owns the DB connection (`:7`), registers all HTTP routes (`:25-137`), parses requests (`:29-33`), embeds business rules (`:46` payment rule, `:108` revenue aggregation), executes raw SQL (`:37,40,50,54,57,133`), and formats responses — touching all 5 domain entities.
Impact: Extreme tight coupling; impossible to unit-test or change one feature without risking regressions everywhere; no separation of config / models / controllers / routes.
Recommendation: Decompose into `config/`, `models/` (repositories + entities), `services/` (auth, notification/payment, reporting), `controllers/` (orchestration), `routes/` (thin HTTP), `middlewares/` (auth + error handling), and a `src/app.js` composition root that wires everything.

### [HIGH] Insecure Password Storage — Custom/Weak Crypto (`AP-HIGH-01`)
File: `src/utils.js:17-23` (`badCrypto`); also `src/AppManager.js:68` and `src/AppManager.js:18`
Description: `badCrypto(pwd)` is a homegrown function: a 10,000-iteration loop concatenating 2-char base64 fragments of the password, then truncating to 10 chars. It is **deterministic, unsalted, and not a cryptographic hash**. New users get `badCrypto(p || "123456")` (`:68`) — a hardcoded weak default password. The seed user uses plaintext `'123'` (`:18`).
Impact: Immediate credential compromise on any DB leak; trivial rainbow-table/brute-force; default-password accounts.
Recommendation: Replace with a salted adaptive KDF — `node:crypto` `scryptSync`/`pbkdf2Sync` + `timingSafeEqual` (or `bcrypt`/`argon2`). Remove the `"123456"` default and the plaintext seed; require a real password.

### [HIGH] Business Logic Embedded in Routes / Fat Controllers (`AP-HIGH-02`)
File: `src/AppManager.js:28-78` (checkout), `src/AppManager.js:80-129` (financial report)
Description: The checkout route orchestrates user lookup/creation, enrollment insert, payment insert, and audit-log insert — and contains the payment rule `cc.startsWith("4") ? "PAID" : "DENIED"` (`:46`). The financial-report route performs all aggregation math inline.
Impact: Violates Single Responsibility and MVC separation; business rules cannot be reused or tested without an HTTP server.
Recommendation: Keep routes thin (parse + validate + serialize); move orchestration to a checkout controller and payment/report rules to services.

### [HIGH] Tight Coupling & Global Mutable State (`AP-HIGH-03`)
File: `src/utils.js:9-10` (`globalCache`, `totalRevenue`); `src/AppManager.js:7` (DB instantiation), `src/AppManager.js:26` (`const self = this`)
Description: Module-level mutable globals `let globalCache = {}` and `let totalRevenue = 0` are shared state; the SQLite DB is instantiated directly inside the class with no dependency injection, and `self = this` is used to escape `this`-binding inside callbacks.
Impact: Race conditions, hidden side effects, inability to inject a test DB or mock; fragile callback `this`-handling.
Recommendation: Encapsulate state in scoped repositories/services injected via a factory (Composition Root); manage the DB connection as an injected dependency.

### [HIGH] Missing Transaction Management & Referential Integrity (`AP-HIGH-04`)
File: `src/AppManager.js:50-63` (multi-step writes), `src/AppManager.js:133` (orphaning DELETE); schema `src/AppManager.js:12-16`
Description: The checkout chain inserts enrollment → payment → audit-log with **no `BEGIN/COMMIT/ROLLBACK`** — a failure mid-chain leaves partial data. `DELETE FROM users` (`:133`) deletes a user but leaves orphan rows in `enrollments`/`payments` (the response even admits this at `:135`). No `FOREIGN KEY` is declared and `PRAGMA foreign_keys` is never enabled.
Impact: Partial writes corrupt financial state; orphan records break reports and integrity.
Recommendation: Wrap multi-step writes in an atomic transaction with rollback; declare foreign keys and enable `PRAGMA foreign_keys = ON`, with cascade or transactional cleanup on delete.

### [MEDIUM] N+1 Query Bottleneck (`AP-MED-01`)
File: `src/AppManager.js:89-127`
Description: The financial report loops over `courses`, and for each course queries `enrollments`, then for each enrollment issues **two** more queries (`users`, `payments`) — an O(N×M) fan-out implemented as nested callbacks.
Impact: Query count and latency scale quadratically; degrades under load and can exhaust connections.
Recommendation: Replace with a single `JOIN`/`GROUP BY` aggregation (or `WHERE id IN (...)` batch lookups) that returns revenue + student list per course in one or two queries.

### [MEDIUM] Deprecated / Legacy Patterns — Callback Hell (`AP-MED-02`)
File: `src/AppManager.js:37-77` and `src/AppManager.js:83-128`
Description: 4-deep nested `db.get`/`db.run` error-first callback chains (checkout and financial report). `Buffer.from` is used correctly (`utils.js:20`), so the main legacy pattern here is uncontrolled callback nesting.
Impact: Unmaintainable control flow, error-handling scattered across nesting levels, hard to test; fragile against runtime/DB-driver upgrades.
Recommendation: Promisify `sqlite3` helpers and rewrite with `async/await` + `try/catch`; centralize the DB access behind a repository.

### [MEDIUM] Swallowed Errors & Sensitive/Unstructured Logging (`AP-MED-03`)
File: `src/AppManager.js:45` (card+key logged); `src/AppManager.js:133` (err ignored); `src/utils.js:12-14` (`console.log`)
Description: The checkout logs the raw card number and gateway key (`:45`). The DELETE callback ignores `err` entirely (`:133`, `(err) => { res.send(...) }`). Logging is unstructured `console.log`/`logAndCache`. There is no centralized error-handling middleware.
Impact: Masks real failures, leaks PCI data into logs, and returns inconsistent error shapes to clients.
Recommendation: Add a centralized error-handling middleware; catch and log specific errors without secrets/cards; use a structured logger.

### [MEDIUM] Missing / Inconsistent Validation Layer (`AP-MED-04`)
File: `src/AppManager.js:29-35`
Description: The only validation is a presence check `if (!u || !e || !cid || !cc)` — no type/range check on `cid`, no email format check, no card validation. Validation is inline and duplicated by pattern; malformed/missing payloads are not handled uniformly.
Impact: DRY violation; malformed payloads can produce unexpected behavior or 500s; no reusable validation.
Recommendation: Centralize input validation (a validator/schema layer) at the route/controller boundary with uniform error responses.

### [LOW] Magic Numbers & Hardcoded Constants (`AP-LOW-01`)
File: `src/AppManager.js:46` (`startsWith("4")`), `src/AppManager.js:68` (`"123456"`), `src/AppManager.js:108` (`'PAID'`), `src/utils.js:19-22` (`10000`, `10`)
Description: Unexplained literals: the Visa card prefix `"4"`, the default password `"123456"`, the status string `'PAID'`, and the `badCrypto` loop count `10000` / truncation length `10`.
Impact: Obscures business intent; forces multi-file edits when thresholds change.
Recommendation: Extract named constants/config (`VALID_CARD_PREFIXES`, `PAYMENT_STATUS`, etc.) into the config/enum layer.

### [LOW] Poor Naming & Obscure Identifiers (`AP-LOW-02`)
File: `src/AppManager.js:29-33` (`u`,`e`,`p`,`cid`,`cc`), `:52` (`enrId`), `:89`/`:102` (`c`,`enr`); `src/app.js:13` (banner "Frankenstein LMS")
Description: Single-letter request variables (`u`,`e`,`p`,`cid`,`cc`) and short loop vars reduce readability. The startup banner even mislabels the app "Frankenstein LMS" (app.js:13) while the project is an e-commerce API.
Impact: Higher cognitive load; confusing onboarding/debugging.
Recommendation: Use descriptive domain names (`user`, `email`, `password`, `courseId`, `cardNumber`); correct the banner to reflect the real app.

### [LOW] Dead Code & Unwired Symbols (`AP-LOW-03`)
File: `src/AppManager.js:2` (imports `totalRevenue` unused); `src/utils.js:10,25` (`totalRevenue` exported never used); `src/utils.js:9` (`globalCache` written, never read)
Description: `totalRevenue` is imported into `AppManager` but never referenced; it is also exported yet unused anywhere. `globalCache` is only ever written to, never read.
Impact: Dead code that misleads maintainers and adds footprint.
Recommendation: Remove the unused `totalRevenue` import/declaration and the write-only `globalCache` (or wire a real cache/notification service that consumes them).

---

## Notes
- **No SQL-injection (`AP-CRIT-01`) was found** — all queries use parameterized `?` placeholders, so this is *not* reported (findings must be evidence-based).
- The main security exposures are: hardcoded secrets (`AP-CRIT-02`), unauthenticated admin/delete endpoints (`AP-CRIT-03`), and broken password hashing (`AP-HIGH-01`).

---

Total: **14 findings** (3 CRITICAL · 4 HIGH · 4 MEDIUM · 3 LOW)
