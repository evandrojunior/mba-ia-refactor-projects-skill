const crypto = require('crypto');
const logger = require('../lib/logger');
const { DEFAULT_PORT } = require('./constants');

function loadConfig(env = process.env) {
    let tokenSecret = env.TOKEN_SECRET;
    if (!tokenSecret) {
        tokenSecret = crypto.randomBytes(32).toString('hex');
        logger.warn('TOKEN_SECRET não definida: chave aleatória em uso, os tokens expiram ao reiniciar');
    }

    return {
        port: env.PORT || DEFAULT_PORT,
        tokenSecret,
        adminEmail: env.ADMIN_EMAIL,
        adminPassword: env.ADMIN_PASSWORD,
        seedUserPassword: env.SEED_USER_PASSWORD,
    };
}

module.exports = { loadConfig };
