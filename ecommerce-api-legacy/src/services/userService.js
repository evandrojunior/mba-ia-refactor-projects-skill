const { HttpError } = require('../lib/errors');
const { ROLES } = require('../config/constants');

function createUserService({ db, users, enrollments }) {
    return {
        remove: (id) => db.transaction(async (tx) => {
            const user = await users.findById(id, tx);
            if (!user) throw new HttpError(404, 'Usuário não encontrado');

            if (user.role === ROLES.ADMIN && await users.countByRole(ROLES.ADMIN, tx) <= 1) {
                throw new HttpError(409, 'O último administrador não pode ser removido');
            }
            if (await enrollments.existsForUser(id, tx)) {
                throw new HttpError(409, 'Usuário tem matrículas e não pode ser removido');
            }

            await users.remove(id, tx);
        }),
    };
}

module.exports = { createUserService };
