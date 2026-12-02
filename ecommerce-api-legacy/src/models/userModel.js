// UserRepository (models layer). Parameterized queries only; the `pass` column
// is never returned so password hashes can't leak through API responses
// (AP-CRIT-02). Deletes rely on FK ON DELETE CASCADE at the schema level.
class UserRepository {
    constructor(db) {
        this.db = db;
    }

    async findByEmail(email) {
        return this.db.get('SELECT id, name, email FROM users WHERE email = ?', [email]);
    }

    async findById(id) {
        return this.db.get('SELECT id, name, email FROM users WHERE id = ?', [id]);
    }

    async create({ name, email, passwordHash }) {
        const result = await this.db.run(
            'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
            [name, email, passwordHash]
        );
        return { id: result.lastID, name, email };
    }

    async remove(id) {
        return this.db.run('DELETE FROM users WHERE id = ?', [id]);
    }
}

module.exports = UserRepository;
