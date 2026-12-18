const crypto = require('crypto');
const { HttpError } = require('../lib/errors');
const { hashPassword, verifyPassword } = require('../lib/passwords');

function createAuthService({ users, tokens }) {
    // Comparado quando o e-mail não existe, para o tempo de resposta não revelar quais contas existem.
    const decoyHash = hashPassword(crypto.randomBytes(32).toString('hex'));

    return {
        async login({ email, password }) {
            const user = await users.findByEmail(email);
            const matches = await verifyPassword(password, user ? user.pass : await decoyHash);
            if (!user || !matches) throw new HttpError(401, 'Credenciais inválidas');
            return tokens.issue(user.id);
        },

        // O papel e a existência do usuário vêm sempre do banco, nunca do token.
        async authenticate(token) {
            const claims = tokens.read(token);
            const user = claims && await users.findById(claims.sub);
            if (!user) throw new HttpError(401, 'Não autenticado');
            return user;
        },
    };
}

module.exports = { createAuthService };
