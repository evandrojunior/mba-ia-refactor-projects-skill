const { config } = require('../config');
const AppError = require('./appError');

// Bearer-token guard for administrative/destructive endpoints (AP-CRIT-03).
// The token is env-driven via config.authToken; the dev default is documented
// and insecure — set AUTH_TOKEN in real deployments.
function authGuard(req, res, next) {
    const header = req.headers.authorization || '';
    const [scheme, token] = header.split(' ');
    if (scheme !== 'Bearer' || token !== config.authToken) {
        return next(new AppError('Não autorizado', 401));
    }
    return next();
}

module.exports = authGuard;
