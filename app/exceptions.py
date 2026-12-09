class UserAlreadyExistsError(Exception):
    """Raised when trying to create an user with a duplicate telegram_id."""
    pass

class UserNotFoundError(Exception):
    """Raised when an user is not found in the database."""
    pass

class InvalidCredentialsError(Exception):
    """Raised when login or password is incorrect."""
    pass

class InvalidTokenError(Exception):
    """Raised when a token is invalid, expired or revoked."""
    pass

class PermissionDeniedError(Exception):
    """Raised when a user tries to modify a profile they don't have access to."""
    pass

class UserBlockedError(Exception):
    """Raised when a user is blocked and tries to log in or refresh token."""
    pass

class UserDeletedError(Exception):
    """Raised when a deleted user tries to log in or refresh token."""
    pass