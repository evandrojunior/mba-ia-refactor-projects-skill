# Target MVC Architecture Guidelines (Phase 3)

These guidelines define the target MVC architecture across stacks and project maturity levels.

## 1. Layer Responsibilities & Dependency Direction

Requests flow strictly downward; inner layers never depend on HTTP frameworks:

```text
HTTP Request
   │
   ▼
Views / Routes          (HTTP mapping, request parsing, input validation, response formatting)
   │
   ▼
Controllers             (Use-case orchestration, calling services/models, mapping errors/results)
   │
   ├──▶ Services        (Optional/cross-cutting: auth/hashing, notifications, complex reports, transactions)
   ▼
Models / Repositories   (Schema/entities, parameterized persistence queries, domain invariants, DTO serialization)
   │
   ▼
Database / Config / Middlewares
```

### Layer Contracts

1. **`config/` (Configuration Layer)**
   - Single source of truth for `SECRET_KEY`, `PORT`, `DEBUG`, `DATABASE_URL` / `DB_PATH`, SMTP/gateway settings, and domain constants.
   - Reads from environment variables (`os.environ.get` / `process.env`, optionally loading `.env` if `dotenv` is installed) with explicit safe development defaults—never production secrets hardcoded in code.
   - Provide `.env.example` when appropriate.

2. **`models/` (Data & Domain Model Layer)**
   - Represents domain entities and encapsulates all database reads/writes.
   - **Must:** Use parameterized SQL or ORM `db.session` / `db.select` queries; eliminate N+1 via `JOIN` / `GROUP BY` / batch queries / eager loading; wrap multi-step writes in transactions; provide safe `to_dict()` / serialization helpers that **never** expose `password` or secrets.
   - **Must NOT:** Import `request`, `jsonify`, `req`, `res`, or return HTTP status codes.

3. **`controllers/` (Application / Orchestration Layer)**
   - Coordinates request flow between Views/Routes and Models/Services.
   - Receives validated input data (or delegates via clean interfaces), executes application use cases, and returns structured domain results or raises domain/application exceptions (`NotFoundError`, `ValidationError`, `ConflictError`, `UnauthorizedError`, `BusinessRuleError`).
   - **Must NOT:** Embed raw SQL strings or leak database implementation details.

4. **`views/` or `routes/` (Presentation / Routing Layer)**
   - In REST APIs, **Routes + Serializers/Schemas** serve as the **View** layer (JSON representation + URL routing).
   - Keep a `views/` (or `routes/` + `views/` response formatter) clearly structured so MVC mapping is unambiguous:
     - Option A (Flat MVC): `views/` holds HTTP Blueprints/Routers + JSON response formatters (e.g., `views/routes.py` or `views/<domain>_routes.py` + `views/responses.py`).
     - Option B (Routes + Views): `routes/` defines endpoints/blueprints and `views/` defines response serializers/schemas, delegating to `controllers/`.
   - **Must NOT:** Contain SQL queries, ORM `.query` calls, hashing logic, or complex business conditionals.

5. **`services/` (Cross-Cutting & Domain Services)**
   - Extract when logic spans multiple models or external concerns:
     - Password hashing & token verification (`AuthService` / `SecurityService`)
     - Notifications (email/logging adapter without hardcoded SMTP passwords)
     - Complex multi-table reports / checkout orchestration

6. **`middlewares/` (Cross-Cutting HTTP Concerns)**
   - Centralized error handler mapping custom application errors (`400`, `401`, `403`, `404`, `409`, `500`) to consistent JSON responses without leaking stack traces or secrets.
   - Auth/admin protection middleware for protected or administrative endpoints — must verify cryptographically signed tokens (HMAC/JWT signed with `SECRET_KEY` from env, carrying identity + expiry, compared in constant time), never compare the request token against a static shared token.

7. **Composition Root (`app.py` or `src/app.js` / `src/server.js`)**
   - Creates the app (`create_app()` factory pattern recommended for testability), loads `config`, initializes DB/repositories, wires dependencies (Dependency Injection), registers middlewares/error handlers, and registers views/routes.

---

## 2. Adapting to Different Project Types

### Case A: Monolith / God Class (e.g., `code-smells-project`, `ecommerce-api-legacy`)
- Extract `config/`, `database/` (connection/pool factory + schema/seed), `models/`, `controllers/`, `views/` (routes + response formatting), `services/`, `middlewares/`, and a clean entry point (`app.py` / `src/app.js`).
- Break God files by **domain** (`produto`, `usuario`, `pedido`, `relatorio`; or `user`, `course`, `enrollment`, `payment`, `checkout`, `report`).

### Case B: Partially Organized Project (e.g., `task-manager-api`)
- Do **not** blindly rewrite working domain models or break existing filenames if keeping/evolving them is cleaner—instead, **complete the missing MVC architecture**:
  - Extract `config/` out of `app.py` and `services/notification_service.py`.
  - Introduce `controllers/` so `routes/` stop querying ORM models (`Task.query...`, `db.session.commit()`) directly.
  - Keep/refine `models/` (fix MD5 → secure hash, remove `password` from `to_dict()`, replace `datetime.utcnow()` and `Model.query.get()`).
  - Add `middlewares/error_handler.py` (and auth guard if needed) + `views/` response/serializer helpers (or organize route blueprints cleanly under `views/`/`routes/`).
  - Update `seed.py` or helper scripts if imports change.

---

## 3. Target Directory Layouts by Stack

### Python / Flask
```text
src/ (or project root with clean packages if entrypoint expectations require app.py at root)
├── app.py                     # Composition root / create_app()
├── config/
│   └── settings.py            # Env-based config & domain constants
├── database/
│   └── db.py                  # Connection/ORM setup & schema initialization
├── models/
│   └── <domain>_model.py
├── controllers/
│   └── <domain>_controller.py
├── views/
│   ├── <domain>_routes.py     # Blueprints / URL rules
│   └── responses.py           # Consistent JSON response formatting
├── services/
│   └── ...                    # Security/hashing, notifications, reports
└── middlewares/
    └── error_handler.py       # Centralized exception -> HTTP JSON mapping
```
> **Entry point compatibility:** If the original project boots with `python app.py` or `flask run` from root, keep a thin `app.py` at root (either as the composition root itself or importing `create_app` from `src/app.py`) so existing run commands continue to work seamlessly.

### Node.js / Express
```text
src/
├── app.js                     # Express app factory & composition root (exports app, boots when main)
├── config/
│   └── index.js               # Env-based config & constants
├── database/
│   └── db.js                  # Promisified SQLite/DB helper, FK PRAGMA, schema & seed
├── models/
│   └── <domain>Model.js
├── controllers/
│   └── <domain>Controller.js
├── views/
│   ├── <domain>Routes.js      # Express Routers
│   └── responseView.js        # Consistent JSON/HTTP response helpers
├── services/
│   └── ...                    # Auth/crypto, checkout, financial report
└── middlewares/
    └── errorHandler.js        # Centralized Express error middleware
```
> **Package.json compatibility:** Keep `"main": "src/app.js"` and `"start": "node src/app.js"` working out of the box!

---

## 4. Backward Compatibility & Security Precedence Checklist

Before finishing Phase 3, verify:
1. **Audit Recommendation Precedence:** Every `CRITICAL` and `HIGH` finding's `Recommendation` from Phase 2 is applied **in full**—including protecting related user-management routes (`POST /users`, `PUT /users/<id>`, `DELETE /users/<id>`) and preventing privilege escalation via `role`/`tipo` fields in request payloads. Whenever a `CRITICAL`/`HIGH` `Recommendation` conflicts with preserving an existing HTTP contract (e.g., adding auth/role guards on previously public routes so unauthenticated/unauthorized calls return `401`/`403`, restricting `role` assignment, removing backdoor endpoints, or stripping sensitive fields), **the `CRITICAL`/`HIGH` `Recommendation` prevails** and any contract change must be documented.
2. Every non-conflicting original HTTP path, HTTP method, and expected status code still works.
3. Original request payload field names are still accepted (e.g., if legacy clients send `usr`, `eml`, `pwd`, `c_id`, `card`, accept those keys cleanly at the boundary while mapping them to descriptive internal names like `name`, `email`, `password`, `courseId`, `cardNumber`).
4. Response JSON keys expected by existing consumers remain compatible (while stripping leaked secrets/passwords!).
