"""Exceções de domínio/aplicação. O mapeamento para HTTP é feito em middlewares/error_handler.py."""


class AppError(Exception):
    status_code = 500
    default_message = "Erro interno do servidor"

    def __init__(self, message=None):
        self.message = message or self.default_message
        super().__init__(self.message)


class ValidationError(AppError):
    status_code = 400
    default_message = "Dados inválidos"


class UnauthorizedError(AppError):
    status_code = 401
    default_message = "Autenticação necessária"


class ForbiddenError(AppError):
    status_code = 403
    default_message = "Acesso negado"


class NotFoundError(AppError):
    status_code = 404
    default_message = "Recurso não encontrado"


class ConflictError(AppError):
    status_code = 409
    default_message = "Conflito de dados"
