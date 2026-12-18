const express = require('express');
const { asyncHandler } = require('../middlewares/asyncHandler');

function createRoutes({ authController, checkoutController, reportController, userController, requireAdmin }) {
    const router = express.Router();

    router.post('/checkout', asyncHandler(checkoutController.checkout));
    router.post('/login', asyncHandler(authController.login));
    router.get('/admin/financial-report', requireAdmin, asyncHandler(reportController.financialReport));
    router.delete('/users/:id', requireAdmin, asyncHandler(userController.remove));

    return router;
}

module.exports = { createRoutes };
