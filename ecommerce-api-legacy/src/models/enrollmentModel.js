function createEnrollmentModel(db) {
    return {
        exists: async ({ userId, courseId }, executor = db) => Boolean(await executor.get(
            'SELECT 1 FROM enrollments WHERE user_id = ? AND course_id = ?',
            [userId, courseId],
        )),

        existsForUser: async (userId, executor = db) =>
            Boolean(await executor.get('SELECT 1 FROM enrollments WHERE user_id = ?', [userId])),

        async create({ userId, courseId }, executor = db) {
            const { lastID } = await executor.run(
                'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
                [userId, courseId],
            );
            return lastID;
        },
    };
}

module.exports = { createEnrollmentModel };
