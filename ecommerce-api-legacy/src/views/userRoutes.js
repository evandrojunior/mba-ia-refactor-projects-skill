const { Router } = require('express');
const authGuard = require('../middlewares/authGuard');

// User/auth routes: /api/login issues HMAC-signed tokens (AP-CRIT-03); the
// destructive route is guarded by the signed-token auth middleware.
module.exports = function createUserRoutes(userController) {
    const router = Router();
    router.post('/api/login', (req, res, next) => userController.login(req, res, next));
    router.delete('/api/users/:id', authGuard, (req, res, next) =>
        userController.remove(req, res, next)
    );
    return router;
};
