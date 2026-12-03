"""Typed application errors mapped to HTTP status codes by the error handler."""


class AppError(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class ValidationError(AppError):
    def __init__(self, message: str = "Validação falhou"):
        super().__init__(message, 400)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Credenciais inválidas"):
        super().__init__(message, 401)


class ForbiddenError(AppError):
    def __init__(self, message: str = "Acesso negado"):
        super().__init__(message, 403)


class NotFoundError(AppError):
    def __init__(self, message: str = "Recurso não encontrado"):
        super().__init__(message, 404)


class ConflictError(AppError):
    def __init__(self, message: str = "Conflito de dados"):
        super().__init__(message, 409)
