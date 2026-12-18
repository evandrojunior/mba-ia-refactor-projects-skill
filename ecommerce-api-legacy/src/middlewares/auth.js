const { HttpError } = require('../lib/errors');
const { ROLES } = require('../config/constants');
const { asyncHandler } = require('./asyncHandler');

function createRequireAdmin({ authService }) {
    return asyncHandler(async (req, res, next) => {
        const [scheme, token] = (req.headers.authorization || '').split(' ');
        if (scheme !== 'Bearer' || !token) throw new HttpError(401, 'Não autenticado');

        const user = await authService.authenticate(token);
        if (user.role !== ROLES.ADMIN) throw new HttpError(403, 'Acesso negado');
        next();
    });
}

module.exports = { createRequireAdmin };
