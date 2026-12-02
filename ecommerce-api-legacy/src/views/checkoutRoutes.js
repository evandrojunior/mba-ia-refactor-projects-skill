const { Router } = require('express');

// View/routing layer: maps HTTP to the controller. No SQL, no business logic.
module.exports = function createCheckoutRoutes(checkoutController) {
    const router = Router();
    router.post('/api/checkout', (req, res, next) =>
        checkoutController.create(req, res, next)
    );
    return router;
};
