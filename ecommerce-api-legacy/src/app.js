const express = require('express');
const { loadConfig } = require('./config');
const { TOKEN_TTL_MS } = require('./config/constants');
const { createDatabase } = require('./database');
const { createSchema } = require('./database/schema');
const { seedDatabase } = require('./database/seed');
const { createUserModel } = require('./models/userModel');
const { createCourseModel } = require('./models/courseModel');
const { createEnrollmentModel } = require('./models/enrollmentModel');
const { createPaymentModel } = require('./models/paymentModel');
const { createAuditLogModel } = require('./models/auditLogModel');
const { createReportModel } = require('./models/reportModel');
const { createAuthService } = require('./services/authService');
const { createCheckoutService } = require('./services/checkoutService');
const { createReportService } = require('./services/reportService');
const { createUserService } = require('./services/userService');
const { createAuthController } = require('./controllers/authController');
const { createCheckoutController } = require('./controllers/checkoutController');
const { createReportController } = require('./controllers/reportController');
const { createUserController } = require('./controllers/userController');
const { createRequireAdmin } = require('./middlewares/auth');
const { errorHandler } = require('./middlewares/errorHandler');
const { createRoutes } = require('./routes');
const { createTokens } = require('./lib/tokens');
const logger = require('./lib/logger');

async function buildApp(config, db = createDatabase()) {
    const models = {
        users: createUserModel(db),
        courses: createCourseModel(db),
        enrollments: createEnrollmentModel(db),
        payments: createPaymentModel(db),
        auditLogs: createAuditLogModel(db),
        reports: createReportModel(db),
    };

    await createSchema(db);
    await seedDatabase(models, config);

    const tokens = createTokens(config.tokenSecret, TOKEN_TTL_MS);
    const authService = createAuthService({ ...models, tokens });
    const checkoutService = createCheckoutService({ db, ...models });
    const reportService = createReportService(models);
    const userService = createUserService({ db, ...models });

    const app = express();
    app.use(express.json());
    app.use('/api', createRoutes({
        authController: createAuthController({ authService }),
        checkoutController: createCheckoutController({ checkoutService }),
        reportController: createReportController({ reportService }),
        userController: createUserController({ userService }),
        requireAdmin: createRequireAdmin({ authService }),
    }));
    app.use(errorHandler);
    return app;
}

async function main() {
    const config = loadConfig();
    const app = await buildApp(config);
    app.listen(config.port, () => logger.info(`LMS API rodando na porta ${config.port}`));
}

if (require.main === module) {
    main().catch((error) => {
        logger.error(error.stack);
        process.exit(1);
    });
}

module.exports = { buildApp };
