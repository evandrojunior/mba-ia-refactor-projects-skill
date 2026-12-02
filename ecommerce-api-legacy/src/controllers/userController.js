const AppError = require('../middlewares/appError');

// Thin controller for user deletion. The destructive route is guarded by the
// auth middleware (AP-CRIT-03); the actual cascade delete is handled by the
// repository + FK ON DELETE CASCADE at the schema level (AP-HIGH-04).
class UserController {
    constructor(userRepo, responseView) {
        this.userRepo = userRepo;
        this.responseView = responseView;
    }

    async remove(req, res, next) {
        try {
            const id = Number(req.params.id);
            if (!Number.isInteger(id) || id < 1) {
                throw new AppError('Bad Request', 400);
            }

            const user = await this.userRepo.findById(id);
            if (!user) {
                throw new AppError('Usuário não encontrado', 404);
            }

            // CASCADE removes the user's enrollments and payments.
            await this.userRepo.remove(id);
            return this.responseView.ok(res, {
                msg: 'Usuário deletado. Matrículas e pagamentos foram removidos em cascata.',
                deleted_user_id: id,
            });
        } catch (err) {
            return next(err);
        }
    }
}

module.exports = UserController;
