# Refactoring Playbook & Validation Guide (Phase 3)

Apply these concrete before/after transformation patterns during Phase 3. Always use libraries already present in the project or built into the language standard library so the application boots without requiring external network installs.

---

## Pattern 1: SQL Injection → Parameterized Queries

**Before (Python sqlite3):**
```python
cursor.execute("SELECT * FROM produtos WHERE id = " + str(id))
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")
```

**After:**
```python
cursor.execute(
    "SELECT id, nome, descricao, preco, estoque, categoria, ativo, criado_em FROM produtos WHERE id = ?",
    (product_id,),
)
```
For dynamic filters (`buscar_produtos`), build `conditions` and `params` lists dynamically and pass `tuple(params)` to `cursor.execute(...)`. Remove any `/admin/query` endpoint executing arbitrary client SQL.

---

## Pattern 2: Hardcoded Secrets & Response Leaks → Env Config & Safe DTOs

**Before (Python & Node.js):**
```python
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
# /health returning "secret_key": "minha-chave-super-secreta-123"
```
```js
const config = { dbPass: "senha_super_secreta_prod_123", paymentGatewayKey: "pk_live_1234567890abcdef" };
```

**After (Python `config/settings.py`):**
```python
import os
import secrets

class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    DB_PATH = os.environ.get("DB_PATH", "loja.db")
    PORT = int(os.environ.get("PORT", "5000"))
```
**After (Node.js `src/config/index.js`):**
```js
const config = {
    port: Number(process.env.PORT) || 3000,
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || 'dev_gateway_key_placeholder',
    smtpUser: process.env.SMTP_USER || 'no-reply@example.local',
};
```
And in serializers (`to_dict()` / `/health`): **exclude** `password`, `senha`, `secret_key`, `db_path`, and `debug` flags.

---

## Pattern 3: Plaintext / MD5 / Custom Crypto → Secure Stdlib/Built-in Hashing

**Before:**
```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
```
```js
function badCrypto(pwd) { /* truncated base64 loop */ }
```

**After (Python — using `werkzeug.security`, bundled with Flask):**
```python
from werkzeug.security import generate_password_hash, check_password_hash

def hash_password(raw_password: str) -> str:
    return generate_password_hash(raw_password)

def verify_password(stored_hash: str, raw_password: str) -> bool:
    return check_password_hash(stored_hash, raw_password)
```
> Note on legacy seed compatibility: If existing seeded DB rows have plaintext or MD5 values in legacy tests, either hash seeded users with `hash_password(...)` during DB init/seed (preferred for fresh DBs/in-memory DBs) or support upgrade-on-login if an existing DB file already exists.

**After (Node.js — using built-in `node:crypto` `scryptSync`):**
```js
const crypto = require('node:crypto');

function hashPassword(password) {
    const salt = crypto.randomBytes(16).toString('hex');
    const derived = crypto.scryptSync(password, salt, 64).toString('hex');
    return `${salt}:${derived}`;
}

function verifyPassword(password, storedHash) {
    const [salt, key] = storedHash.split(':');
    if (!salt || !key) return false;
    const derived = crypto.scryptSync(password, salt, 64);
    const keyBuf = Buffer.from(key, 'hex');
    return keyBuf.length === derived.length && crypto.timingSafeEqual(keyBuf, derived);
}
```

---

## Pattern 4: God Class / Fat Routes → MVC Decomposition with Dependency Injection

**Before (Node.js `AppManager.js` or Flask fat routes):**
Route handler directly calls `this.db.get(...)`, `Task.query.get(...)`, validates fields, hashes passwords, logs, and sends responses.

**After (Route → Controller → Service/Model):**
```js
// views/checkoutRoutes.js
router.post('/api/checkout', (req, res, next) => checkoutController.create(req, res, next));

// controllers/checkoutController.js
class CheckoutController {
    constructor(checkoutService, responseView) {
        this.checkoutService = checkoutService;
        this.responseView = responseView;
    }

    async create(req, res, next) {
        try {
            const payload = {
                name: req.body.usr ?? req.body.name,
                email: req.body.eml ?? req.body.email,
                password: req.body.pwd ?? req.body.password,
                courseId: req.body.c_id ?? req.body.courseId,
                cardNumber: req.body.card ?? req.body.cardNumber,
            };
            const result = await this.checkoutService.processCheckout(payload);
            return this.responseView.ok(res, result);
        } catch (err) {
            return next(err);
        }
    }
}
```

---

## Pattern 5: Global Mutable State → Request/Factory-Scoped Dependencies

**Before:**
```python
db_connection = None
def get_db():
    global db_connection
    ...
```
```js
let globalCache = {};
let totalRevenue = 0;
```

**After:**
- Inject a `Database` instance or `CacheService` via the Composition Root (`create_app()` / `src/app.js`).
- In Python SQLite: use Flask `g` per-request connection (`teardown_appcontext` closes it) or explicit connection context manager; enable `PRAGMA foreign_keys = ON`.
- In Node.js: inject `db` wrapper and an encapsulated `CacheService` instance into repositories/services rather than exporting mutable module globals.

---

## Pattern 6: N+1 Queries → SQL `JOIN` / Aggregation / Eager Loading

**Before (Python SQLAlchemy):**
```python
for t in Task.query.all():
    user = User.query.get(t.user_id)
    cat = Category.query.get(t.category_id)
```

**After (SQLAlchemy 2.0 eager loading):**
```python
from sqlalchemy.orm import joinedload

tasks = db.session.execute(
    db.select(Task).options(joinedload(Task.user), joinedload(Task.category))
).scalars().all()
```

**Before (Raw SQL / Node.js nested `forEach` report):**
4 levels of nested queries (`courses` → `enrollments` → `users` → `payments`).

**After (Single SQL `LEFT JOIN` query):**
```sql
SELECT
    c.id AS course_id,
    c.title AS course_title,
    u.name AS student_name,
    p.amount AS paid_amount,
    p.status AS payment_status
FROM courses c
LEFT JOIN enrollments e ON e.course_id = c.id
LEFT JOIN users u ON u.id = e.user_id
LEFT JOIN payments p ON p.enrollment_id = e.id
ORDER BY c.id, e.id
```
Group the flat rows in memory in $O(N)$ with a single database round-trip.

---

## Pattern 7: Missing Transactions & Orphan Deletes → Atomic Transactions + Foreign Keys

**Before:**
Multiple `INSERT`/`UPDATE` statements without `rollback`, or `DELETE FROM users WHERE id = ?` leaving orphan rows in `enrollments` and `payments`.

**After:**
- Enable `PRAGMA foreign_keys = ON;` on SQLite connections and define `FOREIGN KEY (...) REFERENCES ... ON DELETE CASCADE` (or explicitly delete child records inside a single `BEGIN TRANSACTION` ... `COMMIT` / `ROLLBACK` block).
- In Python:
```python
with db_connection:  # auto-commits on success, rolls back on exception
    ...
```
- In Node.js promisified DB helper:
```js
async runInTransaction(workFn) {
    await this.run('BEGIN TRANSACTION');
    try {
        const result = await workFn();
        await this.run('COMMIT');
        return result;
    } catch (err) {
        await this.run('ROLLBACK');
        throw err;
    }
}
```

---

## Pattern 8: Deprecated APIs → Modern Equivalents

**Python 3.12+ & SQLAlchemy 2.0:**
```python
# Before
datetime.utcnow()
user = User.query.get(user_id)

# After
from datetime import datetime, timezone
def utc_now() -> datetime:
    return datetime.now(timezone.utc)

user = db.session.get(User, user_id)
```

**Node.js Callback Hell → `async/await` Promises:**
```js
// Before
this.db.get(sql, params, (err, row) => { ... });

// After (in database/db.js)
get(sql, params = []) {
    return new Promise((resolve, reject) => {
        this.connection.get(sql, params, (err, row) => {
            if (err) return reject(err);
            resolve(row);
        });
    });
}
```

---

## Pattern 9: Swallowed Errors & Sensitive `print`/`console.log` → Centralized Error Handler & Safe Logger

**Before:**
```python
except:
    return jsonify({'error': 'Erro interno'}), 500
```
```js
console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`);
```

**After:**
- Define typed `AppError` classes (`ValidationError(400)`, `UnauthorizedError(401)`, `ForbiddenError(403)`, `NotFoundError(404)`, `ConflictError(409)`).
- Register `@app.errorhandler(AppError)` / `@app.errorhandler(Exception)` (Flask) or `app.use(errorHandler)` (Express).
- Replace `print`/`console.log` with structured `logging` / logger helper that **masks** sensitive fields (e.g., last 4 digits of card only, never keys or passwords).

---

## Pattern 10: Magic Numbers, Duplication & Poor Naming → Domain Constants & Shared Methods

**Before:**
```python
if faturamento > 10000:
    desconto = faturamento * 0.1
```
Repeated overdue checks (`if t.due_date < datetime.utcnow() and t.status not in ('done', 'cancelled')`).

**After:**
- Define `DISCOUNT_TIERS = [(10000, 0.10), (5000, 0.05), (1000, 0.02)]` in `config/constants.py` and iterate cleanly.
- Reuse `task.is_overdue()` on the `Task` model everywhere instead of duplicating date math.
- Rename `u, e, p, cid, cc` to `customerName, email, password, courseId, cardNumber` while preserving HTTP input mapping.

---

## Pattern 11: Missing Auth/Authz, Fake Tokens & Privilege Escalation → Signed Tokens, Route Guards & Role Protection

When Phase 2 reports `AP-CRIT-03` (missing authentication/authorization or predictable tokens), protecting **only** `DELETE /users/<id>` or `/admin/*` is **insufficient** if `POST /users` or `PUT /users/<id>` remains unauthenticated and accepts `role` (or `tipo`) in the request body—an anonymous attacker can create an `admin` (or promote an existing account), call `/login` for a real token, and bypass every `@requires_admin` guard.

**Static shared tokens are still fake auth.** A guard that compares the request token against a fixed shared secret — `token !== config.authToken` with an env-driven default such as `AUTH_TOKEN=dev_admin_token` — does **not** remediate `AP-CRIT-03`, even when the secret comes from an environment variable: the token is guessable and leakable, carries no identity or expiry, and cannot be revoked per user. The remediation is cryptographic **signing + verification** (HMAC/JWT from `SECRET_KEY`) in every stack — Python and Node alike.

**Before (Python Flask):**
```python
@user_bp.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()
    user.role = data.get("role", "user")  # Anyone can create an admin!

@user_bp.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    data = request.get_json()
    if "role" in data:
        user.role = data["role"]  # Anyone can promote themselves to admin!

@user_bp.route("/users/<int:user_id>", methods=["DELETE"])
@requires_admin
def delete_user(user_id):
    ...
```

**After (Python Flask — Route Guards + Controller Defense-in-Depth):**
```python
# middlewares/auth_middleware.py
def requires_admin(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        user = _authenticate_bearer_token()  # raises UnauthorizedError(401) if missing/invalid
        if not user.is_admin():              # checks exact admin role, not lesser roles
            raise ForbiddenError("Acesso restrito a administradores")
        g.current_user = user
        return f(*args, **kwargs)
    return decorated

# routes/user_routes.py — protect ALL user-management mutating routes
@user_bp.route("/users", methods=["POST"])
@requires_admin
def create_user():
    data = request.get_json(silent=True)
    user = UserController.create_user(data, actor=g.current_user)
    return jsonify(user.to_dict()), 201

@user_bp.route("/users/<int:user_id>", methods=["PUT"])
@requires_admin
def update_user(user_id):
    data = request.get_json(silent=True)
    user = UserController.update_user(user_id, data, actor=g.current_user)
    return jsonify(user.to_dict()), 200

# controllers/user_controller.py — defense-in-depth on role assignment
def create_user(data: dict, actor=None):
    role = data.get("role", "user")
    if role != "user" and (actor is None or not actor.is_admin()):
        raise ForbiddenError("Apenas administradores podem atribuir papéis privilegiados")
    ...

def update_user(user_id: int, data: dict, actor=None):
    if "role" in data and (actor is None or not actor.is_admin()):
        raise ForbiddenError("Apenas administradores podem alterar o papel do usuário")
    ...
```
> **Note for public signup flows:** Only if a domain explicitly requires public self-registration on `POST /users` (e.g., `POST /usuarios` for e-commerce customers), either reject any elevated `role`/`tipo` (`403`) when `actor` is missing or not admin, or ignore `role` completely and force `"user"`/`"cliente"`. User update (`PUT /users/<id>`) and user deletion (`DELETE /users/<id>`) MUST always require authentication and admin authorization (or strict self-ownership with `role` completely forbidden for non-admins). When `AP-CRIT-03` recommends protecting user/admin endpoints with `requires_admin`, apply `@requires_admin` to `POST /users`, `PUT /users/<id>`, and `DELETE /users/<id>` alike.

**Before (Node.js Express — static Bearer comparison):**
```js
// middlewares/authGuard.js — fixed shared token: STILL AP-CRIT-03 (fake auth)
function authGuard(req, res, next) {
    const header = req.headers.authorization || '';
    const [scheme, token] = header.split(' ');
    if (scheme !== 'Bearer' || token !== config.authToken) {
        // ^ fixed secret (default 'dev_admin_token'): no identity, no expiry
        return next(new AppError('Não autorizado', 401));
    }
    return next();
}
```

**After (Node.js Express — signed tokens, identity & role):**
```js
// services/authService.js — HMAC-SHA256 with node:crypto (stdlib only)
function createToken(user) {
    const now = Math.floor(Date.now() / 1000);
    const payload = { sub: user.id, role: user.role, iat: now, exp: now + config.tokenTtlSeconds };
    const body = Buffer.from(JSON.stringify(payload)).toString('base64url');
    const signature = crypto.createHmac('sha256', config.secretKey).update(body).digest('base64url');
    return `${body}.${signature}`;
}

function verifyToken(token) {
    const [body, signature] = String(token || '').split('.');
    if (!body || !signature) return null;
    const expected = crypto.createHmac('sha256', config.secretKey).update(body).digest();
    const provided = Buffer.from(signature, 'base64url');
    if (expected.length !== provided.length || !crypto.timingSafeEqual(expected, provided)) return null;
    let payload;
    try { payload = JSON.parse(Buffer.from(body, 'base64url').toString('utf8')); } catch { return null; }
    if (!payload || typeof payload.exp !== 'number' || payload.exp <= Math.floor(Date.now() / 1000)) return null;
    return payload;
}

// middlewares/authGuard.js — real verification; attaches identity + enforces role
function authGuard(req, res, next) {
    const header = req.headers.authorization || '';
    const [scheme, token] = header.split(' ');
    const payload = scheme === 'Bearer' ? verifyToken(token) : null;
    if (!payload) return next(new AppError('Não autorizado', 401));
    if (payload.role !== 'admin') return next(new AppError('Acesso restrito a administradores', 403));
    req.user = payload;
    return next();
}
```

**Token rules (apply to any stack):**
- Never compare the request token against a static shared secret, and never ship a static default token (`dev_admin_token`, `AUTH_TOKEN`); `SECRET_KEY` comes from env (a random-per-boot dev default is fine — the point is that no fixed shared secret exists in source or docs).
- Sign with HMAC-SHA256 (or JWT), carry identity (`sub`) + role + expiry (`exp`), and compare in constant time (`crypto.timingSafeEqual` / `hmac.compare_digest`).
- **Compare bytes, never `str`:** Python's `hmac.compare_digest` raises `TypeError` when either argument is a non-ASCII `str`, so a malformed `Authorization: Bearer <não-ascii>` header escapes the verification `try` and becomes a `500` instead of the required `401`. Encode both sides (`compare_digest(expected.encode(), provided.encode())`) — never rely on the `str` overload.
- Attach the verified identity (`req.user` / `g.current_user`) and enforce the role on every privileged route; issue tokens through a real login path so the guard is usable and testable.

---

## Phase 3 Mandatory Validation Protocol

After refactoring, execute **all** of the following verification steps:

1. **Static / Import Check:**
   - Python: `python3 -m compileall -q .` (excluding `.opencode/`, `venv/`) and verify `create_app` / `app` imports cleanly.
   - Node.js: `node --check src/app.js` (and check all `.js` files under `src/`).
2. **Runtime Boot & Endpoint Verification:**
   - **Python/Flask:** Either use Flask's `app.test_client()` in a one-off verification script **and/or** boot the real server on an ephemeral port (e.g., `PORT=5099`) and exercise endpoints with `curl` or `urllib`, then kill the test server process cleanly.
   - **Node.js/Express:** Boot `PORT=3099 node src/app.js` in the background, wait until listening, exercise all endpoints (`POST /api/checkout` valid + denied, `GET /api/admin/financial-report`, `DELETE /api/users/:id`, etc.), assert HTTP status codes and JSON payloads, and terminate the background server process cleanly.
   - **Note for `task-manager-api`:** Also verify `seed.py` runs cleanly (`python3 seed.py`) against the refactored code and test endpoints (`/health`, `/tasks`, `/tasks/search`, `/tasks/stats`, `/users`, `/login`, `/reports/summary`, `/categories`).
3. **Zero-Regression & Audit-Compliance Check:**
   - Confirm no hardcoded secrets or password hashes appear in API responses.
   - Confirm every `CRITICAL`/`HIGH` finding's `Recommendation` was applied **in full** (including `401`/`403` enforcement on every route recommended for protection, not just a subset).
   - **Anti-Escalation Check (Mandatory whenever user/auth routes exist):** Verify at runtime that:
     - `POST /users` (or `POST /usuarios`) and `PUT /users/<id>` reject unauthenticated requests (`401` when `@requires_admin` applies, or `403` if public signup forbids elevated `role`) and reject non-admin role creation/elevation (`403`).
     - An anonymous caller CANNOT create an `admin` user via `POST /users`, CANNOT promote a user to `admin` via `PUT /users/<id>`, and CANNOT log in as a newly created/promoted user to call `DELETE /users/<id>` or `/categories/<id>`.
     - An authenticated `admin` token succeeds on `POST /users`, `PUT /users/<id>`, `DELETE /users/<id>`, and admin routes.
   - **Signed-Token Check (Mandatory whenever auth guards exist):** Verify at runtime that:
     - A valid signed token succeeds on every protected/admin route.
     - A missing/malformed `Authorization` header, a forged or tampered signature, a non-ASCII signature, and an expired token each return `401`.
     - A legacy static shared token (e.g., `dev_admin_token` / `AUTH_TOKEN`) returns `401` — static token comparison must not exist anywhere in the refactored code.
     - A valid token with a non-admin role returns `403` on admin-only routes.
   - Confirm all originally reported `CRITICAL`/`HIGH`/`MEDIUM`/`LOW` findings and deprecated APIs are eliminated.
