from datetime import datetime, timedelta
from typing import Optional
from jose import jwt
from passlib.context import CryptContext
import os
import secrets
import re
import pyotp


# Secret key should be loaded from environment variable in production
SECRET_KEY = os.getenv("SECRET_KEY", "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7")
REFRESH_SECRET_KEY = os.getenv("REFRESH_SECRET_KEY", "refresh_secret_key_change_in_production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, REFRESH_SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            raise jwt.JWTError("Invalid token type")
        return payload
    except jwt.JWTError:
        raise jwt.JWTError("Could not validate access token")


def verify_refresh_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, REFRESH_SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "refresh":
            raise jwt.JWTError("Invalid token type")
        return payload
    except jwt.JWTError:
        raise jwt.JWTError("Could not validate refresh token")


def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Validate password strength based on security requirements.
    Returns (is_valid, error_message)
    """
    # Check minimum length
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"

    # Check for uppercase letter
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"

    # Check for lowercase letter
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"

    # Check for digit
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"

    # Check for special character
    if not re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password):
        return False, "Password must contain at least one special character"

    return True, ""


def create_password_reset_token(email: str) -> str:
    """Generate a password reset token (JWT)"""
    expire = datetime.utcnow() + timedelta(hours=1)
    to_encode = {"sub": email, "type": "reset", "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def verify_password_reset_token(token: str) -> Optional[str]:
    """Verify password reset token and return email if valid"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        token_type = payload.get("type")

        if not email or token_type != "reset":
            return None

        return email
    except jwt.JWTError:
        return None


def generate_mfa_secret() -> str:
    """Generate a new MFA secret for TOTP"""
    return pyotp.random_base32()


def get_mfa_qr_uri(user_email: str, secret: str) -> str:
    """Generate QR code URI for MFA setup"""
    totp = pyotp.TOTP(secret)
    return totp.provisioning_uri(
        name=user_email,
        issuer_name="Multi-AI Orchestrium",
        initial_count=1
    )


def verify_mfa_token(secret: str, token: str) -> bool:
    """Verify the provided MFA token against the secret"""
    totp = pyotp.TOTP(secret)
    return totp.verify(token, valid_window=1)  # Allow 1-step window for timing issues


def generate_backup_codes() -> list[str]:
    """Generate backup codes for MFA"""
    codes = []
    for _ in range(10):  # Generate 10 backup codes
        code = secrets.token_urlsafe(6)[:8].upper()  # Generate 8-character uppercase code
        codes.append(code)
    return codes


def verify_backup_code(backup_codes: list[str], code: str) -> bool:
    """Verify if the provided backup code is valid and not yet used"""
    code_upper = code.upper()
    return code_upper in backup_codes


def remove_used_backup_code(backup_codes: list[str], code: str) -> list[str]:
    """Remove the used backup code from the list"""
    code_upper = code.upper()
    if code_upper in backup_codes:
        backup_codes = [c for c in backup_codes if c != code_upper]
    return backup_codes
