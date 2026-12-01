# Project Analysis Heuristics (Phase 1)

Use these heuristics to inspect any backend codebase in Phase 1 without modifying any files.

## 1. Scope & File Discovery Rules

When scanning the project directory:
- **Include:** Source code files (`.py`, `.js`, `.ts`, `.mjs`, `.cjs`, `.java`, `.kt`, `.go`, `.rb`, `.php`, `.cs`), dependency manifests, configuration files, `.env*`, schema/migration files, and `.http`/test files.
- **Exclude from source file count and LOC:**
  - Skill & agent folders: `.opencode/`, `.claude/`, `.agents/`
  - Version control & IDE: `.git/`, `.vscode/`, `.idea/`
  - Dependencies & build artifacts: `node_modules/`, `venv/`, `.venv/`, `env/`, `__pycache__/`, `.pytest_cache/`, `dist/`, `build/`, `target/`, `bin/`, `obj/`
  - Generated DBs, logs, reports: `*.db`, `*.sqlite`, `*.sqlite3`, `*.log`, `reports/`
  - Lockfiles: `package-lock.json`, `poetry.lock`, `yarn.lock`, `pnpm-lock.yaml`, `Cargo.lock`

Count exact source files and total lines of code (e.g., `wc -l` on the discovered source files).

---

## 2. Language & Framework Detection Matrix

| Manifest / Indicators | Language | Framework / Stack | Version / Runtime Hints |
|---|---|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py`, `*.py` | Python | Look for `flask`, `fastapi`, `django`, `tornado`, `aiohttp` | Check `python3 --version`, pin versions in `requirements.txt` (e.g., `flask==3.1.1`) |
| `package.json`, `tsconfig.json`, `*.js`, `*.ts` | JavaScript / TypeScript | Look in `dependencies`: `express`, `fastify`, `nestjs`, `koa`, `hapi` | Check `node -v`, `"type": "module"` vs CommonJS `require()` |
| `go.mod`, `*.go` | Go | Look for `gin-gonic/gin`, `labstack/echo`, `gofiber/fiber`, `net/http` | Check `go version` |
| `pom.xml`, `build.gradle`, `*.java` | Java | Look for `spring-boot-starter-web`, `quarkus`, `micronaut` | Check `java -version` |
| `*.csproj`, `Program.cs` | C# / .NET | ASP.NET Core | Check `<TargetFramework>` |

Also inspect **declared vs. actually used dependencies**: flag packages listed in `requirements.txt` or `package.json` that are never imported (e.g., `marshmallow`, `python-dotenv`, `requests`).

---

## 3. Database & Persistence Detection

Look for connection strings, drivers, ORMs, and schema definitions:
- **SQLite:** `sqlite3`, `sqlite:///`, `:memory:`, `*.db`
- **PostgreSQL / MySQL:** `psycopg2`, `asyncpg`, `pg`, `mysql2`, `pymysql`, `DATABASE_URL`
- **ORMs / Query Builders:** `SQLAlchemy` / `Flask-SQLAlchemy`, `Django ORM`, `Prisma`, `Sequelize`, `TypeORM`, `Knex`, `Mongoose`
- **Tables / Collections Extraction:**
  - Raw SQL: scan `CREATE TABLE [IF NOT EXISTS] <name>` statements.
  - ORM Models: scan classes inheriting from `db.Model`, `Base`, `Model`, or schema definitions (`prisma.schema`, Mongoose `Schema`).
  - Record exact table/entity names found (e.g., `produtos, usuarios, pedidos, itens_pedido` or `users, courses, enrollments, payments, audit_logs`).

---

## 4. Domain & Endpoint Mapping

Infer the business domain from:
1. README / `package.json` description / API root route (`/`).
2. Route paths and HTTP methods (`@app.route`, `@bp.route`, `app.add_url_rule`, `app.get/post/put/delete`, `router.*`).
3. Table/entity names and model fields.

Map every route discovered to its handler function, HTTP method, path, and purpose so Phase 2 and Phase 3 have a complete inventory of endpoints to audit and preserve.

---

## 5. Architecture Classification

Classify the current architecture into one of these profiles (to guide Phase 2 and Phase 3):

1. **Flat / Unstructured Monolith:** All code in 1 to ~5 root/src files (`app.py`, `models.py`, `controllers.py`, `AppManager.js`), no clear separation between HTTP routing, business logic, and data access.
2. **God Class / Procedural Manager:** A central class or module (`AppManager`, `ServiceManager`, `MainHandler`) registers routes, holds DB connections, executes nested callbacks/queries, and formats responses.
3. **Partially Layered (Incomplete MVC):** Folders like `models/`, `routes/`, `services/`, `utils/` exist, **but**:
   - Routes directly import DB session/ORM models and contain business rules, queries, and formatting (Fat Routes / Missing Controllers).
   - Missing dedicated `config/` layer (config hardcoded in entry point or services).
   - Missing centralized error-handling middleware.
   - Validation or serialization duplicated across routes instead of schemas/DTOs.
4. **Layered MVC / Clean Architecture:** Clear separation of `config`, `models`, `controllers`, `views/routes`, `middlewares`, `services` with dependency injection.
