const { HttpError } = require('./errors');

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const CARD_PATTERN = /^\d{13,19}$/;
const ID_PATTERN = /^[1-9]\d*$/;

const badRequest = () => new HttpError(400, 'Bad Request');

function requiredString(value) {
    if (typeof value !== 'string' || value.trim() === '') throw badRequest();
    return value;
}

const normalizeEmail = (value) => requiredString(value).trim().toLowerCase();

function email(value) {
    const normalized = normalizeEmail(value);
    if (!EMAIL_PATTERN.test(normalized)) throw badRequest();
    return normalized;
}

function cardNumber(value) {
    if (!CARD_PATTERN.test(requiredString(value))) throw badRequest();
    return value;
}

// Aceita o inteiro em JSON ou a sua forma textual (parâmetro de URL).
function positiveInteger(value) {
    const isText = typeof value === 'string' && ID_PATTERN.test(value);
    const number = isText ? Number(value) : value;
    if (!Number.isSafeInteger(number) || number <= 0) throw badRequest();
    return number;
}

module.exports = { requiredString, normalizeEmail, email, cardNumber, positiveInteger };
