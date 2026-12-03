// Shared application error. Carries an HTTP status code so the centralized
// error middleware can map it to a consistent JSON response.
class AppError extends Error {
    constructor(message, statusCode = 500) {
        super(message);
        this.name = 'AppError';
        this.statusCode = statusCode;
    }
}

module.exports = AppError;
