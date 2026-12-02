const { Router } = require('express');
const authGuard = require('../middlewares/authGuard');

// Administrative routes require a Bearer token (AP-CRIT-03).
module.exports = function createReportRoutes(reportController) {
    const router = Router();
    router.get('/api/admin/financial-report', authGuard, (req, res, next) =>
        reportController.financialReport(req, res, next)
    );
    return router;
};
