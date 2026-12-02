const crypto = require('node:crypto');

// Salted, adaptive password hashing with the Node.js standard library
// (replaces the homegrown, deterministic, unsalted `badCrypto` truncating
// base64 loop — AP-HIGH-01). Stored format: `scrypt$<saltHex>$<keyHex>`.
function hashPassword(password) {
    const salt = crypto.randomBytes(16).toString('hex');
    const derived = crypto.scryptSync(String(password), salt, 64).toString('hex');
    return `scrypt$${salt}$${derived}`;
}

function verifyPassword(password, storedHash) {
    const parts = String(storedHash).split('$');
    if (parts.length !== 3 || parts[0] !== 'scrypt') return false;
    const [, salt, key] = parts;
    let keyBuf;
    try {
        keyBuf = Buffer.from(key, 'hex');
    } catch {
        return false;
    }
    const derived = crypto.scryptSync(String(password), salt, 64);
    return keyBuf.length === derived.length && crypto.timingSafeEqual(keyBuf, derived);
}

module.exports = { hashPassword, verifyPassword };
