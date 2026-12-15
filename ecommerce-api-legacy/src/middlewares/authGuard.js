const authService = require('../services/authService');
const AppError = require('./appError');

// Auth guard for administrative/destructive endpoints (AP-CRIT-03): verifies a
// real HMAC-SHA256-signed token (identity + expiry, constant-time comparison)
// instead of comparing a static shared Bearer token, then enforces the admin
// role and attaches the verified identity to `req.user`.
function authGuard(req, res, next) {
    const header = req.headers.authorization || '';
    const [scheme, token] = header.split(' ');
    const payload = scheme === 'Bearer' ? authService.verifyToken(token) : null;
    if (!payload) {
        return next(new AppError('Não autorizado', 401));
    }
    if (payload.role !== 'admin') {
        return next(new AppError('Acesso restrito a administradores', 403));
    }
    req.user = payload;
    return next();
}

module.exports = authGuard;
