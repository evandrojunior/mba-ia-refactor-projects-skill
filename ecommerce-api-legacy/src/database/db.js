const sqlite3 = require('sqlite3').verbose();
const { config, constants } = require('../config');

// Promisified SQLite wrapper (Pattern 8: callback hell -> async/await).
// Encapsulates the connection so callers never touch raw callbacks or `this`
// binding, and provides an atomic transaction helper (Pattern 7).
class Database {
    constructor(path = config.dbPath) {
        this.connection = new sqlite3.Database(path);
    }

    // Enforce referential integrity (foreign keys / cascade deletes).
    // Must be set outside a transaction.
    initPragmas() {
        return this.run('PRAGMA foreign_keys = ON');
    }

    get(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.connection.get(sql, params, (err, row) => {
                if (err) return reject(err);
                resolve(row);
            });
        });
    }

    all(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.connection.all(sql, params, (err, rows) => {
                if (err) return reject(err);
                resolve(rows);
            });
        });
    }

    run(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.connection.run(sql, params, function (err) {
                if (err) return reject(err);
                resolve({ lastID: this.lastID, changes: this.changes });
            });
        });
    }

    // Atomic multi-step write. Rolls back on any error (Pattern 7).
    async transaction(workFn) {
        await this.run('BEGIN');
        try {
            const result = await workFn(this);
            await this.run('COMMIT');
            return result;
        } catch (err) {
            await this.run('ROLLBACK');
            throw err;
        }
    }

    close() {
        return new Promise((resolve, reject) => {
            this.connection.close((err) => (err ? reject(err) : resolve()));
        });
    }
}

// Schema with FOREIGN KEY constraints (ON DELETE CASCADE) so deleting a user
// or course removes its orphan enrollments/payments (AP-HIGH-04).
async function initSchema(db) {
    await db.initPragmas();
    await db.run(
        'CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, pass TEXT NOT NULL, role TEXT NOT NULL DEFAULT \'user\')'
    );
    // Migration: CREATE TABLE IF NOT EXISTS is a no-op on an existing
    // database, so a pre-existing users table from the old schema would lack
    // `role` and break both the seed INSERT and the login query. Backfill the
    // column with 'user' as the default — existing accounts are never
    // auto-promoted to admin.
    const userColumns = await db.all('PRAGMA table_info(users)');
    if (!userColumns.some((col) => col.name === 'role')) {
        await db.run("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'");
    }
    await db.run(
        'CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT NOT NULL, price REAL NOT NULL, active INTEGER NOT NULL DEFAULT 1)'
    );
    await db.run(
        `CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
        )`
    );
    await db.run(
        `CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY,
            enrollment_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (enrollment_id) REFERENCES enrollments(id) ON DELETE CASCADE
        )`
    );
    await db.run(
        'CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT NOT NULL, created_at DATETIME NOT NULL)'
    );
}

// Seed data. The user password is hashed with the injected KDF instead of the
// legacy plaintext '123' (AP-HIGH-01). Course ids remain 1 and 2 so existing
// clients using c_id 1/2 keep working. The seeded user holds the `admin` role
// so it can log in and obtain signed tokens for the guarded routes; the
// bootstrap credentials are env-overridable (config.admin*).
async function seed(db, { hashPassword }) {
    await db.run('INSERT INTO users (name, email, pass, role) VALUES (?, ?, ?, ?)', [
        config.adminName,
        config.adminEmail,
        hashPassword(config.adminPassword),
        'admin',
    ]);
    await db.run('INSERT INTO courses (title, price, active) VALUES (?, ?, ?)', [
        'Clean Architecture',
        997.0,
        1,
    ]);
    await db.run('INSERT INTO courses (title, price, active) VALUES (?, ?, ?)', [
        'Docker',
        497.0,
        1,
    ]);
    await db.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [1, 1]);
    await db.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [
        1,
        997.0,
        constants.PAID_STATUS,
    ]);
}

module.exports = { Database, initSchema, seed };
