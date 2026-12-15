const crypto = require('node:crypto');

const { config } = require('../config');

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

// --- Token signing/verification (AP-CRIT-03) ---------------------------------
// HMAC-SHA256 over a base64url JSON payload {sub, role, iat, exp}, compared in
// constant time. Real signed tokens replace the legacy static Bearer
// comparison: identity + expiry, no fixed shared secret.

function createToken(user) {
    const now = Math.floor(Date.now() / 1000);
    const payload = { sub: user.id, role: user.role, iat: now, exp: now + config.tokenTtlSeconds };
    const body = Buffer.from(JSON.stringify(payload)).toString('base64url');
    const signature = crypto.createHmac('sha256', config.secretKey).update(body).digest('base64url');
    return `${body}.${signature}`;
}

function verifyToken(token) {
    if (!token || typeof token !== 'string') return null;
    const [body, signature] = token.split('.');
    if (!body || !signature) return null;
    const expected = crypto.createHmac('sha256', config.secretKey).update(body).digest();
    const provided = Buffer.from(signature, 'base64url');
    if (expected.length !== provided.length || !crypto.timingSafeEqual(expected, provided)) {
        return null;
    }
    let payload;
    try {
        payload = JSON.parse(Buffer.from(body, 'base64url').toString('utf8'));
    } catch {
        return null;
    }
    // `exp` is the instant the token stops being valid: reject as soon as now reaches it.
    if (!payload || typeof payload.exp !== 'number' || payload.exp <= Math.floor(Date.now() / 1000)) {
        return null;
    }
    return payload;
}

module.exports = { hashPassword, verifyPassword, createToken, verifyToken };
