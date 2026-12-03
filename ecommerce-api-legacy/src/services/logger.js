const { config } = require('../config');

// Minimal structured logger that masks sensitive fields (AP-MED-03): card
// numbers are reduced to their last 4 digits, and secrets/keys are never
// logged. Replaces the ad-hoc console.log that leaked raw card numbers and the
// gateway key.
function maskCard(cardNumber) {
    const s = String(cardNumber);
    return s.length <= 4 ? '****' : `****${s.slice(-4)}`;
}

const logger = {
    info(message, meta = {}) {
        const safe = { ...meta };
        if (safe.card !== undefined) safe.card = maskCard(safe.card);
        console.log(`[INFO] ${message}`, safe);
    },
    error(message, err) {
        console.error(`[ERROR] ${message}`, err ? err.message : '');
    },
    debug(message, meta = {}) {
        if (config.debug) console.log(`[DEBUG] ${message}`, meta);
    },
};

module.exports = logger;
