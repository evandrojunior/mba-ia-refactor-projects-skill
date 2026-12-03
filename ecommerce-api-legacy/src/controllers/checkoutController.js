const AppError = require('../middlewares/appError');

// Thin controller: validates input, delegates orchestration to
// CheckoutService, and maps the result to the response view. No SQL, no
// business rules, no hashing here (AP-HIGH-02 / AP-CRIT-04).
class CheckoutController {
    constructor(checkoutService, responseView) {
        this.checkoutService = checkoutService;
        this.responseView = responseView;
    }

    async create(req, res, next) {
        try {
            // Accept legacy field names (usr/eml/pwd/c_id/card) and modern
            // equivalents; map them to descriptive internal names.
            const body = req.body || {};
            let courseId = body.c_id ?? body.courseId;
            courseId = Number(courseId);

            // Centralized, uniform validation (AP-MED-04).
            if (!body.usr && !body.name) {
                throw new AppError('Bad Request', 400);
            }
            if (!body.eml && !body.email) {
                throw new AppError('Bad Request', 400);
            }
            if (!Number.isInteger(courseId) || courseId < 1) {
                throw new AppError('Bad Request', 400);
            }
            if (!body.card && !body.cardNumber) {
                throw new AppError('Bad Request', 400);
            }

            const input = {
                name: body.usr ?? body.name,
                email: body.eml ?? body.email,
                password: body.pwd ?? body.password,
                courseId,
                cardNumber: body.card ?? body.cardNumber,
            };

            const result = await this.checkoutService.processCheckout(input);
            // Preserve the original success contract: { msg, enrollment_id }.
            return this.responseView.ok(res, {
                msg: 'Sucesso',
                enrollment_id: result.enrollmentId,
            });
        } catch (err) {
            return next(err);
        }
    }
}

module.exports = CheckoutController;
