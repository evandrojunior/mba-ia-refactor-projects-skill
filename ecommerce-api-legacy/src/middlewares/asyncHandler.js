// O Express 4 não encaminha rejeições de Promise ao middleware de erro.
const asyncHandler = (handler) => (req, res, next) => handler(req, res, next).catch(next);

module.exports = { asyncHandler };
