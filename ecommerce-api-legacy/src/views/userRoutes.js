const { Router } = require('express');
const authGuard = require('../middlewares/authGuard');

// Destructive route: requires a Bearer token (AP-CRIT-03).
module.exports = function createUserRoutes(userController) {
    const router = Router();
    router.delete('/api/users/:id', authGuard, (req, res, next) =>
        userController.remove(req, res, next)
    );
    return router;
};
