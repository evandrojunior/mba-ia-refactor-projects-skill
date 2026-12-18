const { HttpError } = require('../lib/errors');
const logger = require('../lib/logger');

// eslint-disable-next-line no-unused-vars
function errorHandler(error, req, res, next) {
    let status = 500;
    let message = 'Erro interno';

    if (error instanceof HttpError) {
        ({ status, message } = error);
    } else if (error.status >= 400 && error.status < 500) {
        // Erros do body parser e do roteador: a mensagem original pode repetir a entrada.
        status = error.status;
        message = 'Bad Request';
    } else {
        logger.error(error.stack);
    }

    res.status(status).type('text/plain').send(message);
}

module.exports = { errorHandler };
