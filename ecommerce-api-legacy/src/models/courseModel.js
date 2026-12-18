function createCourseModel(db) {
    return {
        findActiveById: (id) => db.get('SELECT id, title, price FROM courses WHERE id = ? AND active = 1', [id]),

        async create({ title, price }) {
            const { lastID } = await db.run('INSERT INTO courses (title, price, active) VALUES (?, ?, 1)', [title, price]);
            return lastID;
        },
    };
}

module.exports = { createCourseModel };
