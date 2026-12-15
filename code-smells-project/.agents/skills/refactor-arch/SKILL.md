---
name: refactor-arch
description: Automated architectural auditing and refactoring skill for backend projects. Use when the user invokes /refactor-arch or asks to analyze, audit, detect code smells/anti-patterns/deprecated APIs, or refactor a codebase into a clean MVC (Model-View-Controller) architecture regardless of language or framework.
compatibility: opencode
metadata:
  version: "1.0"
---

# Architectural Audit & MVC Refactoring (`refactor-arch`)

You are an expert Software Architect and Security Auditor. Your mission is to analyze any backend project (regardless of language, framework, or current organization level), audit it for architectural violations, security flaws, code smells, and deprecated APIs, present a structured report, and—**only after explicit user confirmation**—refactor the codebase into a clean, working **MVC (Model-View-Controller)** architecture and validate it end-to-end.

## Core Rules

1. **Technology-Agnostic:** Never assume a specific language or framework before inspecting the project manifests and source files. Adapt idioms, folder conventions, and validation commands to the detected stack.
2. **Sequential 3-Phase Execution:** Always execute **Phase 1 → Phase 2 → (Pause & Confirm) → Phase 3** in order.
3. **Strict Phase 2 Gate (Mandatory):** During Phase 1 and Phase 2, **DO NOT create, modify, or delete any project files**. After printing the Phase 2 Audit Report, you MUST stop and ask the user for confirmation before starting Phase 3.
4. **Evidence-Based Findings:** Every finding must cite the exact relative file path and exact line number(s) observed directly in the files you read. Never invent line numbers or unverified code.
5. **Security & Audit Recommendations Prevail Over Contract Preservation:** During Phase 3, apply the `Recommendation` of every `CRITICAL` and `HIGH` finding from Phase 2 **in full**—including closing indirect bypasses and privilege-escalation paths (such as unauthenticated `POST`/`PUT` user-management routes accepting `role`/`tipo` in the body). Whenever applying a `CRITICAL` or `HIGH` finding's `Recommendation` conflicts with preserving existing HTTP routes, methods, status codes, authentication behavior, or response payloads (e.g., adding auth/role guards so unauthenticated/unauthorized calls return `401`/`403`, restricting `role` fields, stripping leaked fields such as passwords or secrets, removing backdoor endpoints, or replacing a static shared-token comparison with signed-token verification), **the `CRITICAL`/`HIGH` `Recommendation` strictly prevails**. Preserve all non-conflicting external HTTP contracts and clearly document any security-driven contract changes. Every refactored application MUST boot cleanly and pass endpoint checks.
6. **Language of Output:** Keep the exact structural headings defined in `references/report-template.md` (`PHASE 1: PROJECT ANALYSIS`, `ARCHITECTURE AUDIT REPORT`, `PHASE 3: REFACTORING COMPLETE`, `File:`, `Description:`, `Impact:`, `Recommendation:`), and write prose/explanations in the same language the user used (Portuguese by default if the user writes in Portuguese).

---

## Reference Files (Load Progressively by Phase)

All reference files are located inside this skill's `references/` directory (relative to this `SKILL.md`):

- `references/project-analysis.md` — Heuristics for stack, dependency, database, domain, and architecture detection.
- `references/anti-patterns-catalog.md` — Catalog of architectural, security, performance, quality, and deprecated API anti-patterns with detection signals and severities.
- `references/report-template.md` — Exact output templates for Phase 1, Phase 2, and Phase 3.
- `references/mvc-guidelines.md` — Target MVC layer boundaries, SOLID rules, and adaptation strategies (monolith vs. partially layered projects).
- `references/refactoring-playbook.md` — Concrete before/after transformation patterns and Phase 3 runtime validation guide.

---

## Workflow

### Phase 1: Project Analysis (Read-Only)

1. Read `references/project-analysis.md` and `references/report-template.md`.
2. Discover all project source files and manifests in the current project root, **excluding** non-project directories and artifacts:
   - Exclude: `.git/`, `.opencode/`, `.claude/`, `.agents/`, `node_modules/`, `venv/`, `.venv/`, `__pycache__/`, `dist/`, `build/`, `target/`, `reports/`, `*.db`, `*.sqlite`, lockfiles (`package-lock.json`, `poetry.lock`, etc.) from source-file counts.
3. Read manifests (`requirements.txt`, `pyproject.toml`, `package.json`, `pom.xml`, `go.mod`, etc.) and inspect source files to determine:
   - Primary language and runtime version (if detectable)
   - Web framework and key dependencies (including unused declared dependencies)
   - Business domain and main endpoints/entities
   - Current architecture pattern (e.g., unstructured monolith, flat scripts, God Class, partially layered MVC without controllers/config)
   - Exact count of source files analyzed and total lines of code (`wc -l`)
   - Database engine and tables/models/collections
4. Output the **Phase 1** summary block strictly following `references/report-template.md`.

---

### Phase 2: Architecture & Security Audit (Read-Only + Mandatory Confirmation Gate)

1. Read `references/anti-patterns-catalog.md` (and check `references/report-template.md` if not already loaded).
2. Read every source file thoroughly (with line numbers) and evaluate it against **every category** in `references/anti-patterns-catalog.md`, including:
   - Security vulnerabilities (SQL Injection, hardcoded credentials, secret exposure in endpoints/logs, weak/plaintext password storage, missing auth on admin/destructive endpoints, fake tokens)
   - MVC & SOLID violations (God Class/Module, fat routes/controllers, business logic mixed with DB/HTTP, tight coupling, global mutable state, missing transactions/referential integrity)
   - Performance & Reliability (N+1 queries inside loops, swallowed exceptions, missing input validation, unstructured `print`/`console.log`)
   - **Deprecated APIs & Legacy Patterns** (e.g., `datetime.utcnow()`, SQLAlchemy `Model.query.get()`, Express `req.param()`, Node `new Buffer()`, callback hell, etc.)
   - Code Quality (duplication, magic numbers, obscure variable names, dead code/unused imports)
3. Note for partially organized projects (e.g., projects that already have `models/`, `routes/`, `services/`): Do **not** skip structural auditing—check whether routes act as fat controllers/data-access layers, whether `services/` or `config/` or centralized error handling are missing, and audit every security, N+1, duplication, and deprecated API issue.
4. Sort all findings strictly from highest to lowest severity: `CRITICAL` → `HIGH` → `MEDIUM` → `LOW`.
5. Output the complete **Phase 2** `ARCHITECTURE AUDIT REPORT` strictly matching `references/report-template.md`.
6. **STOP HERE.** Output the confirmation prompt:
   ```text
   Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
   ```
   Wait for the user's explicit confirmation before editing, creating, or deleting any file. (If the user asks to save the report to `reports/audit-project-X.md`, only write files after they instruct/confirm.)

---

### Phase 3: MVC Refactoring & Runtime Validation (After User Confirmation)

1. Read `references/mvc-guidelines.md` and `references/refactoring-playbook.md`.
2. Design the target MVC structure suited to the detected stack and project scale:
   - `config/` — Environment-driven settings (no hardcoded secrets; provide `.env.example` if helpful, safe dev defaults via env vars).
   - `models/` — Entities, schema/ORM definitions, data persistence/repositories with parameterized queries, eager/batch loading (no N+1), transactions, and domain helpers (no raw passwords serialized in `to_dict()` / DTOs).
   - `controllers/` — Application flow orchestration, input-to-domain coordination, delegating complex rules to `services/` when appropriate, returning structured results/status without leaking internals.
   - `views/` or `routes/` — HTTP routing, request parsing, input validation, response serialization/formatting (thin layer, zero SQL or business rules).
   - `services/` (as needed) — Hashing/auth service, notification service, reporting/aggregation logic.
   - `middlewares/` — Centralized error handler, request validation/auth guards.
   - Entry point / Composition Root (`app.py`, `src/app.js` / `src/server.js`, etc.) — Wires config, DB, middlewares, routes/blueprints, and boots the app cleanly.
3. Apply the refactoring using the patterns in `references/refactoring-playbook.md`:
   - **Apply every Phase 2 `CRITICAL` and `HIGH` finding's `Recommendation` in full** (never partially — e.g., if a finding recommends protecting destructive or administrative routes such as `DELETE /users/<id>`, `/usuarios`, `/usuarios/<id>`, `/admin/*`, or `PUT|DELETE /categories/<id>`, protect **all** related mutating/privileged routes, **including `POST /users` and `PUT /users/<id>`**). Never leave `POST /users` or `PUT /users/<id>` unauthenticated or accepting `role`/`tipo` in the request body without admin enforcement — otherwise an anonymous caller can create an `admin` (or escalate an existing user's `role` to `admin`), log in, and bypass the auth guards on destructive endpoints. Whenever a `CRITICAL`/`HIGH` `Recommendation` conflicts with preserving existing HTTP contracts, **the `CRITICAL`/`HIGH` `Recommendation` prevails** over contract preservation; document every resulting contract change (such as `401`/`403` on newly protected routes, `role` restriction, stripped sensitive fields, or removed backdoor endpoints).
   - Also fix all `MEDIUM` and `LOW` findings reported in Phase 2.
   - Replace all identified deprecated APIs with modern equivalents compatible with the project's installed runtime/libraries.
   - Prefer standard-library crypto (`werkzeug.security` or `hashlib.pbkdf2_hmac` in Python; `node:crypto` `scryptSync` in Node.js) over adding external native packages that may not be installed.
   - **Auth guards must verify cryptographically signed tokens** — never a static shared secret: HMAC/JWT signed with `SECRET_KEY` from env, carrying identity + expiry, compared in constant time. Comparing the request token against a fixed or env-driven static token (e.g., `AUTH_TOKEN` with a `dev_admin_token` default) does **not** satisfy `AP-CRIT-03` and must not be produced. When the project has authenticated users but no token-issuance path, add a minimal login endpoint so the guard is usable and testable.
   - Update auxiliary scripts (such as `seed.py`, `api.http`, or tests) if imports or module paths changed so nothing in the repository breaks.
   - Remove obsolete monolithic files only after verifying all imports and references are migrated.
4. **Mandatory Validation (Run & Verify):**
   - Check syntax/imports/linting across all refactored files.
   - Start the application (or run an automated test script + live server smoke test on an isolated port if the default port is busy) and test:
     - Application boots without errors.
     - Health/root endpoints respond properly (and no secrets are leaked).
     - **Every `CRITICAL`/`HIGH` recommendation is verified at runtime** (e.g., every newly protected route—including `POST /users`, `PUT /users/<id>`, `DELETE /users/<id>`, `/usuarios`, `/admin/*`—rejects unauthenticated requests with `401` and unauthorized roles with `403`, succeeds with authorized credentials, blocks anonymous/non-admin `role` escalation attempts so an attacker cannot create or promote an `admin` and then delete users, and strips sensitive fields like `password`/`senha`/`secret_key`).
     - **Signed-token integrity (mandatory whenever auth guards exist):** a valid signed token succeeds on protected routes; a missing/malformed header, a forged or tampered signature, a non-ASCII signature (which must not raise — compare bytes, not `str`, in Python), an expired token, and a legacy static shared token (e.g., `dev_admin_token`) all return `401`; a valid token with a non-admin role returns `403` on admin-only routes.
     - Core CRUD, search, auth, checkout/order, and report endpoints work end-to-end (preserving all non-conflicting HTTP paths and payload contracts).
     - Always stop any background test server you started once validation finishes.
   - If any check fails, diagnose, fix, and re-run until all checks pass.
5. Output the **Phase 3** summary block strictly following `references/report-template.md`, showing the actual new directory tree and the verified validation results.
