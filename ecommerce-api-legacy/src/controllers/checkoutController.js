const validate = require('../lib/validation');

function createCheckoutController({ checkoutService }) {
    return {
        async checkout(req, res) {
            // Somente estes campos são lidos; qualquer outro (como `role`) é ignorado.
            const body = req.body || {};
            const enrollmentId = await checkoutService.checkout({
                name: validate.requiredString(body.usr),
                email: validate.email(body.eml),
                password: validate.requiredString(body.pwd),
                courseId: validate.positiveInteger(body.c_id),
                cardNumber: validate.cardNumber(body.card),
            });
            res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
        },
    };
}

module.exports = { createCheckoutController };
