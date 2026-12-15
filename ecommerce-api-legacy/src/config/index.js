const crypto = require('node:crypto');

// Configuration layer: single source of truth for settings and domain constants.
//
// Every credential/secret is read from the environment. The values below are
// *insecure development defaults* so the app can boot without a `.env` file;
// they MUST be overridden via environment variables in any real deployment
// (see `.env.example`). No production secret is hardcoded in source.

const asBool = (value, fallback) =>
    value === undefined ? fallback : String(value).toLowerCase() === 'true';

const config = {
    port: Number(process.env.PORT) || 3000,
    dbPath: process.env.DB_PATH || ':memory:',
    dbUser: process.env.DB_USER || 'dev_user',
    dbPass: process.env.DB_PASS || 'dev_insecure_default',
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || 'dev_gateway_key_placeholder',
    smtpUser: process.env.SMTP_USER || 'no-reply@localhost.local',
    // Secret for the auth layer / token signing. Random per boot by default.
    secretKey: process.env.SECRET_KEY || crypto.randomBytes(32).toString('hex'),
    // Lifetime (seconds) of issued auth tokens.
    tokenTtlSeconds: Number(process.env.TOKEN_TTL_SECONDS) || 3600,
    // Bootstrap admin account seeded on first boot. The demo defaults keep
    // the guarded routes usable in this course exercise; override via env in
    // any real environment.
    adminName: process.env.ADMIN_NAME || 'Leonan',
    adminEmail: process.env.ADMIN_EMAIL || 'leonan@fullcycle.com.br',
    adminPassword: process.env.ADMIN_PASSWORD || '123',
    debug: asBool(process.env.DEBUG, false),
};

const constants = {
    // Card prefixes accepted by the (mock) payment gateway. VISA = "4".
    VALID_CARD_PREFIXES: ['4'],
    PAID_STATUS: 'PAID',
    DENIED_STATUS: 'DENIED',
};

module.exports = { config, constants };
