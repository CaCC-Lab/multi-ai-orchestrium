from fastapi import HTTPException, status


class AuthException(HTTPException):
    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        super().__init__(status_code=status_code, detail=detail)


class InvalidCredentialsException(AuthException):
    def __init__(self, detail: str = "Incorrect email or password"):
        super().__init__(detail=detail, status_code=status.HTTP_401_UNAUTHORIZED)


class TokenExpiredException(AuthException):
    def __init__(self, detail: str = "Token has expired"):
        super().__init__(detail=detail, status_code=status.HTTP_401_UNAUTHORIZED)


class InvalidTokenException(AuthException):
    def __init__(self, detail: str = "Could not validate credentials"):
        super().__init__(detail=detail, status_code=status.HTTP_401_UNAUTHORIZED)


class UserInactiveException(AuthException):
    def __init__(self, detail: str = "Inactive user"):
        super().__init__(detail=detail, status_code=status.HTTP_401_UNAUTHORIZED)


class UserAlreadyExistsException(AuthException):
    def __init__(self, detail: str = "User already exists"):
        super().__init__(detail=detail, status_code=status.HTTP_400_BAD_REQUEST)


class UserLockedException(AuthException):
    def __init__(self, detail: str = "Account is locked due to multiple failed login attempts"):
        super().__init__(detail=detail, status_code=status.HTTP_401_UNAUTHORIZED)


class InsufficientPermissionsException(AuthException):
    def __init__(self, detail: str = "Insufficient permissions"):
        super().__init__(detail=detail, status_code=status.HTTP_403_FORBIDDEN)


class PasswordValidationException(AuthException):
    def __init__(self, detail: str = "Password does not meet security requirements"):
        super().__init__(detail=detail, status_code=status.HTTP_400_BAD_REQUEST)


class PasswordMismatchException(AuthException):
    def __init__(self, detail: str = "Current password is incorrect"):
        super().__init__(detail=detail, status_code=status.HTTP_400_BAD_REQUEST)


class RateLimitException(AuthException):
    def __init__(self, detail: str = "Too many requests"):
        super().__init__(detail=detail, status_code=status.HTTP_429_TOO_MANY_REQUESTS)