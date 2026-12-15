const express = require('express');

const { config } = require('./config');
const { Database, initSchema, seed } = require('./database/db');
const logger = require('./services/logger');

const UserRepository = require('./models/userModel');
const CourseRepository = require('./models/courseModel');
const EnrollmentRepository = require('./models/enrollmentModel');
const PaymentRepository = require('./models/paymentModel');
const AuditLogRepository = require('./models/auditLogModel');

const authService = require('./services/authService');
const paymentService = require('./services/paymentService');
const ReportService = require('./services/reportService');
const CheckoutService = require('./services/checkoutService');

const CheckoutController = require('./controllers/checkoutController');
const ReportController = require('./controllers/reportController');
const UserController = require('./controllers/userController');

const responseView = require('./views/responseView');
const createCheckoutRoutes = require('./views/checkoutRoutes');
const createReportRoutes = require('./views/reportRoutes');
const createUserRoutes = require('./views/userRoutes');

const { errorHandler, notFound } = require('./middlewares/errorHandler');

// Composition root / factory (AP-CRIT-04). Wires config, DB, repositories,
// services, controllers, routes, and middleware. Exported so tests can build
// the app without booting the server.
async function createApp() {
    // 1) Database + schema + seed (dependency-injected KDF for the seed user).
    const db = new Database(config.dbPath);
    await initSchema(db);
    await seed(db, { hashPassword: authService.hashPassword });

    // 2) Repositories (models / data-access layer).
    const userRepo = new UserRepository(db);
    const courseRepo = new CourseRepository(db);
    const enrollmentRepo = new EnrollmentRepository(db);
    const paymentRepo = new PaymentRepository(db);
    const auditRepo = new AuditLogRepository(db);

    // 3) Services (cross-cutting + orchestration).
    const checkoutService = new CheckoutService({
        db,
        userRepo,
        courseRepo,
        enrollmentRepo,
        paymentRepo,
        auditRepo,
        authService,
        paymentService,
        logger,
    });
    const reportService = new ReportService(courseRepo);

    // 4) Controllers (use-case orchestration).
    const checkoutController = new CheckoutController(checkoutService, responseView);
    const reportController = new ReportController(reportService, responseView);
    const userController = new UserController(userRepo, authService, responseView);

    // 5) Express app + middleware.
    const app = express();
    app.use(express.json());

    // 6) Routes (thin view layer; admin/destructive routes are guarded).
    app.use(createCheckoutRoutes(checkoutController));
    app.use(createReportRoutes(reportController));
    app.use(createUserRoutes(userController));

    // 7) Centralized error handling.
    app.use(notFound);
    app.use(errorHandler);

    return { app, db };
}

// Boot when run directly (npm start); otherwise export the factory.
if (require.main === module) {
    createApp()
        .then(({ app }) => {
            app.listen(config.port, () => {
                logger.info(`ecommerce-api-legacy rodando na porta ${config.port}`);
            });
        })
        .catch((err) => {
            logger.error('Falha ao iniciar a aplicação', err);
            process.exit(1);
        });
}

module.exports = { createApp };
