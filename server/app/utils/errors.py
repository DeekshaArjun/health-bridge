"""Domain and HTTP error classes mapped cleanly to standard API errors."""


class AppError(Exception):
    """Base application error carrying a safe client-facing message and HTTP code."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        details: list | None = None,
    ):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or []


class ValidationError(AppError):
    def __init__(self, message: str = "Please check the information and try again.", details: list | None = None):
        super().__init__("VALIDATION_ERROR", message, 400, details)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Authentication is required."):
        super().__init__("UNAUTHORIZED", message, 401)


class ForbiddenError(AppError):
    def __init__(self, message: str = "You are not authorized to perform this action."):
        super().__init__("FORBIDDEN", message, 403)


class NotFoundError(AppError):
    def __init__(self, message: str = "The requested resource was not found."):
        super().__init__("NOT_FOUND", message, 404)


class ConflictError(AppError):
    def __init__(self, message: str = "Request conflicts with the current resource state."):
        super().__init__("CONFLICT", message, 409)


class ServiceUnavailableError(AppError):
    def __init__(self, message: str = "Required service is temporarily unavailable."):
        super().__init__("SERVICE_UNAVAILABLE", message, 503)
