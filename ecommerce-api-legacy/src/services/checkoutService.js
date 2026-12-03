const AppError = require('../middlewares/appError');
const { constants } = require('../config');

// Checkout use-case orchestration. Coordinates the models/services inside a
// single atomic transaction (Pattern 7): find-or-create user, enroll, create
// payment, and write an audit log — all-or-nothing.
class CheckoutService {
    constructor({
        db,
        userRepo,
        courseRepo,
        enrollmentRepo,
        paymentRepo,
        auditRepo,
        authService,
        paymentService,
        logger,
    }) {
        this.db = db;
        this.userRepo = userRepo;
        this.courseRepo = courseRepo;
        this.enrollmentRepo = enrollmentRepo;
        this.paymentRepo = paymentRepo;
        this.auditRepo = auditRepo;
        this.authService = authService;
        this.paymentService = paymentService;
        this.logger = logger;
    }

    async processCheckout({ name, email, password, courseId, cardNumber }) {
        const course = await this.courseRepo.findActiveById(courseId);
        if (!course) {
            throw new AppError('Curso não encontrado', 404);
        }

        // Payment decision short-circuits before any write (a denied card
        // creates no user, enrollment, or payment).
        const status = this.paymentService.evaluateCard(cardNumber);
        if (status === constants.DENIED_STATUS) {
            throw new AppError('Pagamento recusado', 400);
        }

        this.logger.info('Processando checkout', { card: cardNumber });

        return this.db.transaction(async () => {
            let user = await this.userRepo.findByEmail(email);
            if (!user) {
                if (!password) {
                    throw new AppError('Bad Request', 400);
                }
                const passwordHash = this.authService.hashPassword(password);
                user = await this.userRepo.create({ name, email, passwordHash });
            }

            const enrollment = await this.enrollmentRepo.create({
                userId: user.id,
                courseId: course.id,
            });
            await this.paymentRepo.create({
                enrollmentId: enrollment.id,
                amount: course.price,
                status,
            });
            await this.auditRepo.record(`Checkout curso ${course.id} por ${user.id}`);

            return { enrollmentId: enrollment.id, paymentStatus: status };
        });
    }
}

module.exports = CheckoutService;
