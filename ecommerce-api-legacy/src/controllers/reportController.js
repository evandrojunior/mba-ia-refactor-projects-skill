// Thin controller for the administrative financial report. Delegates all
// aggregation to ReportService and returns its result verbatim (the original
// response array shape is preserved by the service).
class ReportController {
    constructor(reportService, responseView) {
        this.reportService = reportService;
        this.responseView = responseView;
    }

    async financialReport(req, res, next) {
        try {
            const report = await this.reportService.getFinancialReport();
            return this.responseView.ok(res, report);
        } catch (err) {
            return next(err);
        }
    }
}

module.exports = ReportController;
