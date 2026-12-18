module.exports = Object.freeze({
    DEFAULT_PORT: 3000,
    TOKEN_TTL_MS: 60 * 60 * 1000,
    ROLES: Object.freeze({ ADMIN: 'admin', STUDENT: 'student' }),
    PAYMENT_STATUS: Object.freeze({ PAID: 'PAID', DENIED: 'DENIED' }),
    APPROVED_CARD_PREFIX: '4',
});
