const logger = require('../services/logger');

// Centralized error handler (Pattern 9). Maps AppError.statusCode -> HTTP
// status and returns a consistent JSON error body. Never leaks stack traces,
// secrets, or raw driver details to clients.
function errorHandler(err, req, res, next) {
    const statusCode = err.statusCode || 500;
    if (statusCode >= 500) {
        logger.error(err.message || 'Erro interno', err);
    }
    return res.status(statusCode).json({ error: err.message || 'Erro interno' });
}

// Fallback for unmatched routes.
function notFound(req, res) {
    return res.status(404).json({ error: 'Rota não encontrada' });
}

module.exports = { errorHandler, notFound };
