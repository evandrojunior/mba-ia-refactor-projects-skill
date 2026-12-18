const validate = require('../lib/validation');

function createUserController({ userService }) {
    return {
        async remove(req, res) {
            await userService.remove(validate.positiveInteger(req.params.id));
            res.type('text/plain').send('Usuário deletado');
        },
    };
}

module.exports = { createUserController };
