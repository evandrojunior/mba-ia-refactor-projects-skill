const { PAYMENT_STATUS } = require('../config/constants');

function createReportService({ reports }) {
    return {
        async financialReport() {
            const byCourse = new Map();

            for (const row of await reports.listCourseEnrollments()) {
                if (!byCourse.has(row.courseId)) {
                    byCourse.set(row.courseId, { course: row.course, revenue: 0, students: [] });
                }
                if (row.enrollmentId === null) continue;

                const entry = byCourse.get(row.courseId);
                if (row.status === PAYMENT_STATUS.PAID) entry.revenue += row.amount;
                entry.students.push({ student: row.student, paid: row.amount ?? 0 });
            }

            return [...byCourse.values()];
        },
    };
}

module.exports = { createReportService };
