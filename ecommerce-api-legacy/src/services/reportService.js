const { constants } = require('../config');

// Financial report aggregation. Consumes the single JOIN produced by the model
// layer and groups the flat rows in O(N) memory (Pattern 6). Preserves the
// original response shape: [{ course, revenue, students: [{ student, paid }] }].
class ReportService {
    constructor(courseRepo) {
        this.courseRepo = courseRepo;
    }

    async getFinancialReport() {
        const rows = await this.courseRepo.findReportRows();

        const byCourse = new Map();
        for (const row of rows) {
            let entry = byCourse.get(row.course_id);
            if (!entry) {
                entry = { course: row.course_title, revenue: 0, students: [] };
                byCourse.set(row.course_id, entry);
            }

            // A course with no enrollments yields one row with a null
            // enrollment_id; skip it so `students` stays an empty list.
            if (row.enrollment_id === null || row.enrollment_id === undefined) continue;

            if (row.payment_status === constants.PAID_STATUS && row.paid_amount != null) {
                entry.revenue += row.paid_amount;
            }
            entry.students.push({
                student: row.student_name != null ? row.student_name : 'Unknown',
                paid: row.paid_amount != null ? row.paid_amount : 0,
            });
        }

        return Array.from(byCourse.values());
    }
}

module.exports = ReportService;
