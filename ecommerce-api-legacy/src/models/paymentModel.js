function createPaymentModel(db) {
    return {
        create: ({ enrollmentId, amount, status }, executor = db) => executor.run(
            'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
            [enrollmentId, amount, status],
        ),
    };
}

module.exports = { createPaymentModel };
