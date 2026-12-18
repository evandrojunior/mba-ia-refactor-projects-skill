const crypto = require('crypto');
const { promisify } = require('util');

const scrypt = promisify(crypto.scrypt);
const SALT_BYTES = 16;
const KEY_BYTES = 64;

async function hashPassword(plain) {
    const salt = crypto.randomBytes(SALT_BYTES);
    const key = await scrypt(plain, salt, KEY_BYTES);
    return `${salt.toString('hex')}:${key.toString('hex')}`;
}

async function verifyPassword(plain, stored) {
    const [salt, key] = stored.split(':');
    const candidate = await scrypt(plain, Buffer.from(salt, 'hex'), KEY_BYTES);
    return crypto.timingSafeEqual(candidate, Buffer.from(key, 'hex'));
}

module.exports = { hashPassword, verifyPassword };
