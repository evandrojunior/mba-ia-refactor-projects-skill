const crypto = require('crypto');

function createTokens(secret, ttlMs) {
    const sign = (body) => crypto.createHmac('sha256', secret).update(body).digest('base64url');

    return {
        issue(userId) {
            const claims = { sub: userId, exp: Date.now() + ttlMs };
            const body = Buffer.from(JSON.stringify(claims)).toString('base64url');
            return `${body}.${sign(body)}`;
        },

        // Devolve as claims, ou null se o token for inválido ou estiver expirado.
        read(token) {
            const [body, signature, extra] = token.split('.');
            if (!body || !signature || extra !== undefined) return null;

            const expected = Buffer.from(sign(body));
            const received = Buffer.from(signature);
            if (expected.length !== received.length || !crypto.timingSafeEqual(expected, received)) return null;

            const claims = JSON.parse(Buffer.from(body, 'base64url'));
            return claims.exp > Date.now() ? claims : null;
        },
    };
}

module.exports = { createTokens };
