const validate = require('../lib/validation');

function createAuthController({ authService }) {
    return {
        async login(req, res) {
            const body = req.body || {};
            const token = await authService.login({
                email: validate.normalizeEmail(body.eml),
                password: validate.requiredString(body.pwd),
            });
            res.status(200).json({ token });
        },
    };
}

module.exports = { createAuthController };
