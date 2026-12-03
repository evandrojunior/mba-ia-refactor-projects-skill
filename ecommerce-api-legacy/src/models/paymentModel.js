// PaymentRepository (models layer).
class PaymentRepository {
    constructor(db) {
        this.db = db;
    }

    async create({ enrollmentId, amount, status }) {
        const result = await this.db.run(
            'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
            [enrollmentId, amount, status]
        );
        return { id: result.lastID, enrollmentId, amount, status };
    }
}

module.exports = PaymentRepository;
