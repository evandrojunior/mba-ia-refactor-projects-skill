const TABLES = [
    `CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        pass TEXT NOT NULL,
        role TEXT NOT NULL CHECK (role IN ('admin', 'student'))
    )`,
    `CREATE TABLE courses (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        price REAL NOT NULL,
        active INTEGER NOT NULL
    )`,
    `CREATE TABLE enrollments (
        id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL REFERENCES users (id),
        course_id INTEGER NOT NULL REFERENCES courses (id),
        UNIQUE (user_id, course_id)
    )`,
    `CREATE TABLE payments (
        id INTEGER PRIMARY KEY,
        enrollment_id INTEGER NOT NULL UNIQUE REFERENCES enrollments (id),
        amount REAL NOT NULL,
        status TEXT NOT NULL
    )`,
    'CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT NOT NULL, created_at DATETIME NOT NULL)',
];

async function createSchema(db) {
    await db.run('PRAGMA foreign_keys = ON');
    for (const table of TABLES) await db.run(table);
}

module.exports = { createSchema };
