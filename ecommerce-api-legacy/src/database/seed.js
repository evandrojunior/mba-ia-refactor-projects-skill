const crypto = require('crypto');
const { hashPassword } = require('../lib/passwords');
const { normalizeEmail } = require('../lib/validation');
const { ROLES, PAYMENT_STATUS } = require('../config/constants');
const logger = require('../lib/logger');

async function seedDatabase({ users, courses, enrollments, payments }, config) {
    // Sem SEED_USER_PASSWORD, a conta de exemplo recebe uma senha aleatória que ninguém conhece.
    const studentPassword = config.seedUserPassword || crypto.randomBytes(32).toString('hex');
    const studentId = await users.create({
        name: 'Leonan',
        email: 'leonan@fullcycle.com.br',
        passwordHash: await hashPassword(studentPassword),
        role: ROLES.STUDENT,
    });

    const courseId = await courses.create({ title: 'Clean Architecture', price: 997.0 });
    await courses.create({ title: 'Docker', price: 497.0 });

    const enrollmentId = await enrollments.create({ userId: studentId, courseId });
    await payments.create({ enrollmentId, amount: 997.0, status: PAYMENT_STATUS.PAID });

    await seedAdmin(users, config);
}

async function seedAdmin(users, { adminEmail, adminPassword }) {
    if (!adminEmail || !adminPassword) {
        logger.warn('ADMIN_EMAIL e ADMIN_PASSWORD não definidas: nenhum admin foi criado');
        return;
    }

    const email = normalizeEmail(adminEmail);
    if (await users.findByEmail(email)) throw new Error('ADMIN_EMAIL já pertence a outra conta');

    await users.create({
        name: 'Admin',
        email,
        passwordHash: await hashPassword(adminPassword),
        role: ROLES.ADMIN,
    });
}

module.exports = { seedDatabase };
