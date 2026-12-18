// `executor` é a transação em andamento; sem ele, a consulta vai direto ao banco.
function createUserModel(db) {
    return {
        findById: (id, executor = db) =>
            executor.get('SELECT id, name, email, role FROM users WHERE id = ?', [id]),

        findByEmail: (email, executor = db) =>
            executor.get('SELECT id, pass, role FROM users WHERE email = ?', [email]),

        async create({ name, email, passwordHash, role }, executor = db) {
            const { lastID } = await executor.run(
                'INSERT INTO users (name, email, pass, role) VALUES (?, ?, ?, ?)',
                [name, email, passwordHash, role],
            );
            return lastID;
        },

        async countByRole(role, executor = db) {
            const { total } = await executor.get('SELECT COUNT(*) AS total FROM users WHERE role = ?', [role]);
            return total;
        },

        remove: (id, executor = db) => executor.run('DELETE FROM users WHERE id = ?', [id]),
    };
}

module.exports = { createUserModel };
