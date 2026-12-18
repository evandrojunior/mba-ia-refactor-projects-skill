const { HttpError } = require('../lib/errors');
const { hashPassword, verifyPassword } = require('../lib/passwords');
const { ROLES, PAYMENT_STATUS } = require('../config/constants');
const { authorizePayment } = require('./paymentService');
const logger = require('../lib/logger');

function createCheckoutService({ db, users, courses, enrollments, payments, auditLogs }) {
    async function assertPassword(password, user) {
        if (!(await verifyPassword(password, user.pass))) throw new HttpError(401, 'Credenciais inválidas');
    }

    return {
        async checkout({ name, email, password, courseId, cardNumber }) {
            const course = await courses.findActiveById(courseId);
            if (!course) throw new HttpError(404, 'Curso não encontrado');

            // O scrypt roda fora da transação para não segurar a fila do banco.
            const knownUser = await users.findByEmail(email);
            if (knownUser) await assertPassword(password, knownUser);
            const passwordHash = knownUser ? null : await hashPassword(password);

            const status = authorizePayment(cardNumber);
            logger.info(`Pagamento ${status} no cartão final ${cardNumber.slice(-4)}`);
            if (status === PAYMENT_STATUS.DENIED) throw new HttpError(400, 'Pagamento recusado');

            return db.transaction(async (tx) => {
                const user = await users.findByEmail(email, tx);
                // Conta criada por outra requisição depois da primeira consulta: a senha também vale para ela.
                if (user && user.id !== knownUser?.id) await assertPassword(password, user);

                const userId = user ? user.id : await users.create({
                    name,
                    email,
                    passwordHash: passwordHash || await hashPassword(password),
                    role: ROLES.STUDENT,
                }, tx);

                if (await enrollments.exists({ userId, courseId }, tx)) {
                    throw new HttpError(409, 'Usuário já matriculado neste curso');
                }

                const enrollmentId = await enrollments.create({ userId, courseId }, tx);
                await payments.create({ enrollmentId, amount: course.price, status }, tx);
                await auditLogs.record(`Checkout curso ${courseId} por ${userId}`, tx);
                return enrollmentId;
            });
        },
    };
}

module.exports = { createCheckoutService };
