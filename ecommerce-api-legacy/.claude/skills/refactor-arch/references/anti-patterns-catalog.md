# Anti-Patterns & Code Smells Catalog (Phase 2)

Audit every source file against the catalog below. Every reported finding **must** include:
- Exact severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`)
- Exact file path and line number(s) (`file.py:42` or `file.py:40-58`)
- Concrete description grounded in the observed code
- Architectural/security impact
- Actionable recommendation

---

## CRITICAL Severity

### 1. SQL Injection & Arbitrary Query Execution (`AP-CRIT-01`)
- **Signals:**
  - String concatenation or interpolation inside SQL execution:
    - Python: `cursor.execute("SELECT ... " + var)`, `f"SELECT ... {var}"`, `%` formatting in SQL
    - JS/TS: `db.run(\`... ${var}\`)`, `"SELECT ... " + req.body.x`
  - Endpoints accepting raw SQL from request body/params and executing it directly (e.g., `/admin/query` running `dados.get("sql")`).
- **Impact:** Full database compromise (data exfiltration, tampering, table deletion).
- **Remediation:** Use parameterized queries/placeholders (`?`, `%s`, `:param`) or ORM query builders; remove arbitrary SQL execution endpoints.

### 2. Hardcoded Credentials & Secret Exposure (`AP-CRIT-02`)
- **Signals:**
  - Literal secrets in source code: `SECRET_KEY = "..."`, `password = "..."`, `dbPass`, `paymentGatewayKey`, `smtpUser`/`email_password`, API keys (`pk_live_...`, `sk_...`), hardcoded DB URIs with credentials.
  - Sensitive data returned in HTTP responses (e.g., `/health` returning `secret_key`, `db_path`, `debug`; `User.to_dict()` returning `password` or password hash).
- **Impact:** Credential theft via repository access or unauthenticated public endpoints.
- **Remediation:** Move all secrets/configs to environment variables (`os.environ.get` / `process.env`) via a `config` module; strip sensitive fields (`password`, `secret_key`, internal paths) from all API responses and serializers.

### 3. Missing Authentication / Authorization & Fake Auth (`AP-CRIT-03`)
- **Signals:**
  - Destructive or administrative routes without auth/role checks (`/admin/reset-db`, `/admin/query`, `/admin/financial-report`, `DELETE /users/:id`).
  - Mock/predictable authentication tokens in production paths (e.g., `'fake-jwt-token-' + str(user.id)`), or missing token verification middleware on protected resources.
  - Static shared-token comparison used as "auth": `token === config.authToken` / `process.env.AUTH_TOKEN` with a fixed or dev default (e.g., `dev_admin_token`) — an env-driven static token is still fake auth (guessable, no identity, no expiry).
- **Impact:** Any unauthenticated actor can wipe data, access private reports, or impersonate users.
- **Remediation:** Implement real token signing/verification (HMAC/JWT signed with `SECRET_KEY` from env, carrying identity + expiry, compared in constant time) and authentication/role-authorization middlewares on admin and mutating routes; issue tokens through a real login path; never accept a static shared-token comparison as remediation; remove or strictly guard destructive reset endpoints.

### 4. God Class / God Module — Severe MVC Violation (`AP-CRIT-04`)
- **Signals:**
  - Single file or class (>150–200 lines or handling 3+ distinct domain entities) mixing HTTP route registration, request parsing, business rules, raw SQL/ORM queries, and response formatting (e.g., `AppManager.js`, monolithic `models.py`, monolithic `controllers.py`).
- **Impact:** Tight coupling across unrelated domains; impossible to unit test or modify one feature safely without risking regressions everywhere.
- **Remediation:** Decompose by domain and MVC responsibility into `config/`, `models/`, `controllers/`, `views/routes/`, `services/`, and `middlewares/`.

---

## HIGH Severity

### 5. Insecure Password Storage (Plaintext, Weak Hash, or Custom Crypto) (`AP-HIGH-01`)
- **Signals:**
  - Passwords inserted/compared directly in plaintext (`WHERE email = ? AND senha = ?`, `INSERT INTO users ... '123456'`).
  - Obsolete/broken hash algorithms (`hashlib.md5`, `hashlib.sha1`, unsalted `sha256`).
  - Custom/homegrown hashing functions (`badCrypto`, Base64 encoding/truncation loops).
- **Impact:** Immediate compromise of all user credentials on database leak or rainbow-table/brute-force attack.
- **Remediation:** Use salted adaptive KDFs: `werkzeug.security.generate_password_hash` / `check_password_hash` or `hashlib.pbkdf2_hmac`/`scrypt` (Python); `crypto.scryptSync` + `crypto.timingSafeEqual` (Node.js) or `bcrypt`/`argon2`.

### 6. Business Logic Embedded in Routes / Fat Controllers (`AP-HIGH-02`)
- **Signals:**
  - Even in projects with `routes/` or `controllers/`: route handlers directly executing ORM/SQL queries (`Task.query.all()`, `db.session.commit()`), computing domain metrics/discounts/overdue states, performing multi-step checkout/order orchestration, or manipulating DB transactions.
  - Conversely, `models/` containing reporting/discount math or HTTP-oriented error dictionaries.
- **Impact:** Violates Single Responsibility and MVC separation; prevents logic reuse across endpoints/CLI/jobs and forces HTTP mocking to test business rules.
- **Remediation:** Keep Routes/Views thin (HTTP parsing, validation, response formatting); move orchestration to Controllers and domain/cross-cutting rules to Models/Services.

### 7. Tight Coupling & Global Mutable State (`AP-HIGH-03`)
- **Signals:**
  - Module-level mutable globals (`db_connection = None`, `global db_connection`, `let globalCache = {}`, `let totalRevenue = 0`, in-memory `self.notifications = []` shared state).
  - Direct instantiation of DB/services inside route/controller modules instead of dependency injection or app-context factory (`check_same_thread=False` global SQLite singleton).
- **Impact:** Concurrency bugs, race conditions, hidden side effects, and inability to inject mocks/test databases.
- **Remediation:** Encapsulate state in scoped repositories/services injected via constructor or factory (Composition Root); manage DB connections per request/context or pool.

### 8. Missing Transaction Management & Referential Integrity (`AP-HIGH-04`)
- **Signals:**
  - Multi-step writes (e.g., creating order + creating order items + decrementing stock; creating enrollment + payment + audit log) without atomic transaction (`BEGIN`/`COMMIT`/`ROLLBACK` or `db.session` rollback on error).
  - `DELETE` operations on parent records (users, categories, courses) that leave orphan rows in child tables (`enrollments`, `payments`, `tasks`) or lack foreign keys / transactional cleanup.
- **Impact:** Partial writes corrupt inventory/financial state; orphan records break reports and integrity.
- **Remediation:** Wrap multi-step writes in atomic transactions with explicit rollback; enforce `FOREIGN KEY` constraints (`PRAGMA foreign_keys = ON` in SQLite) and handle cascade/soft-delete/transactional cleanup cleanly.

---

## MEDIUM Severity

### 9. N+1 Query Bottleneck (`AP-MED-01`)
- **Signals:**
  - Database queries (`cursor.execute`, `Model.query.get`, `Model.query.filter_by`, `db.get`, `db.all`) executed inside `for`, `while`, `.forEach`, or `.map` loops (e.g., fetching items per order, fetching user/category per task, counting tasks per category, nested `courses -> enrollments -> users -> payments` callbacks).
- **Impact:** Query count scales linearly/quadratically with data size ($O(N)$ or $O(N \times M)$), degrading latency and exhausting DB connections.
- **Remediation:** Replace loop queries with SQL `JOIN`s, `GROUP BY` aggregations, `WHERE id IN (...)` batch lookups, or ORM eager loading (`joinedload` / `selectinload`).

### 10. Deprecated APIs & Legacy Language Patterns (`AP-MED-02`)
- **Signals (check across the detected stack):**
  - **Python / Flask / SQLAlchemy:**
    - `datetime.utcnow()` / `datetime.utcfromtimestamp()` (deprecated in Python 3.12+) → replace with `datetime.now(timezone.utc)` (or timezone-aware helper).
    - `Model.query.get(id)` (SQLAlchemy 1.x legacy API deprecated in SQLAlchemy 2.0) → replace with `db.session.get(Model, id)` or `db.session.execute(db.select(...))`.
    - `@app.before_first_request` (removed in Flask 2.3+) → initialize in app factory / CLI / context setup.
    - `flask.Markup` / `flask.escape` (moved to `markupsafe`).
    - `type(x) == list` → `isinstance(x, list)`.
  - **Node.js / Express:**
    - `new Buffer(...)` (deprecated/unsafe) → `Buffer.from(...)` / `Buffer.alloc(...)`.
    - `crypto.createCipher()` / `createDecipher()` (deprecated/insecure) → `crypto.createCipheriv()`.
    - `url.parse()` (deprecated) → `new URL()`.
    - `req.param(...)` (deprecated Express) → `req.params`, `req.query`, `req.body`.
    - `res.send(status, body)` / `app.del()` (deprecated Express) → `res.status(status).send(body)` / `app.delete()`.
    - Deeply nested error-first callbacks ("Callback Hell" in `sqlite3` / `fs`) → promisified helpers with `async/await` and `try/catch`.
- **Impact:** Runtime deprecation warnings, breakage on minor/major runtime upgrades, and unmaintainable control flow.
- **Remediation:** Migrate every occurrence to its modern, non-deprecated equivalent.

### 11. Decentralized / Swallowed Error Handling & Sensitive/Unstructured Logging (`AP-MED-03`)
- **Signals:**
  - Bare `except:` or empty `catch` blocks that hide failure causes (`except: return jsonify({'error': 'Erro interno'}), 500`), or ignoring `err` in callbacks (`(err) => { res.send(...) }`).
  - Returning raw `str(e)` / internal exceptions directly to HTTP clients.
  - Using `print()` or `console.log()` instead of structured logging (`logging` module / logger service), especially logging sensitive values (credit card numbers, passwords, API keys).
- **Impact:** Masks bugs, leaks internal stack/DB details to attackers, or exposes PII/PCI data in logs.
- **Remediation:** Add centralized error-handling middleware/decorators, catch specific exceptions, never log secrets/cards/passwords, and use a dedicated logger.

### 12. Code Duplication & Missing/Inconsistent Validation Layer (`AP-MED-04`)
- **Signals:**
  - Identical business/validation logic copy-pasted across multiple routes or modules (e.g., overdue date check duplicated in 5 places instead of calling `task.is_overdue()`; email regex duplicated in `user_routes.py` and `utils/helpers.py`; order item serialization duplicated in two functions).
  - Manual `if not field` / `if len(...)` checks repeated inline across create/update routes instead of reusable validators or schema libraries (e.g., `marshmallow` declared in `requirements.txt` but unused).
  - Missing JSON/body null-safety (`request.get_json()` returning `None` accessed directly with `dados.get(...)`).
- **Impact:** Violates DRY; validation rules drift out of sync and malformed payloads trigger 500 errors.
- **Remediation:** Centralize domain methods on Models, extract shared validators/schemas, and handle missing/malformed payloads uniformly.

---

## LOW Severity

### 13. Magic Numbers & Hardcoded Business Constants (`AP-LOW-01`)
- **Signals:**
  - Unexplained literal numbers or strings in conditionals/loops (`faturamento > 10000`, `* 0.1`, `cc.startsWith("4")`, `i < 10000`, `priority <= 2`, `len(title) < 3`, hardcoded status lists repeated inline).
- **Impact:** Obscures business intent and forces multi-file edits when thresholds change.
- **Remediation:** Extract named constants or configuration/enum definitions (`DISCOUNT_TIERS`, `VISA_CARD_PREFIX`, `VALID_ORDER_STATUSES`).

### 14. Poor Naming & Obscure Identifiers (`AP-LOW-02`)
- **Signals:**
  - Single-letter or cryptic variable/payload names (`u`, `e`, `p`, `cid`, `cc`, `t`, `c`, `d`, `td`, `enrId`, `p1..p5`) outside trivial comprehension indices.
  - Generic names like `AppManager`, `helpers.py`, `process_task_data`.
- **Impact:** Increases cognitive load and slows onboarding/debugging.
- **Remediation:** Use descriptive domain names internally while keeping external API compatibility if required.

### 15. Dead Code, Unused Imports & Unwired Dependencies (`AP-LOW-03`)
- **Signals:**
  - Unused module imports (`import os, sys, json, time, math, hashlib` where unused).
  - Declared dependencies in `requirements.txt` or `package.json` never imported anywhere (`marshmallow`, `requests`, `python-dotenv`).
  - Unused helper functions or unreachable branches.
- **Impact:** Clutters code, increases dependency footprint, and misleads maintainers.
- **Remediation:** Remove unused imports/dead functions and either wire useful dependencies (`python-dotenv`, `marshmallow`) or prune unused ones.
