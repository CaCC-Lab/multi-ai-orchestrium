from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from .. import database, models, schemas, security, dependencies, exceptions
from ..vibe_logging import get_vibe_logger
from datetime import timedelta, datetime
import time

# Shared storage for MFA login sessions
mfa_login_sessions = {}

# Rate limiting data structures
login_attempts = {}  # {ip_address: [timestamp1, timestamp2, ...]}
MAX_LOGIN_ATTEMPTS = 5  # Max attempts per 15 minutes
LOGIN_ATTEMPT_WINDOW = 15 * 60  # 15 minutes in seconds

router = APIRouter(
    tags=["authentication"]
)

# Initialize VibeLogger
vibe = get_vibe_logger()

def record_failed_login_attempt(ip_address: str):
    """
    Record a failed login attempt for rate limiting purposes
    """
    current_time = time.time()

    if ip_address not in login_attempts:
        login_attempts[ip_address] = []

    # Remove attempts older than the window
    login_attempts[ip_address] = [
        timestamp for timestamp in login_attempts[ip_address]
        if current_time - timestamp < LOGIN_ATTEMPT_WINDOW
    ]

    # Add the current attempt
    login_attempts[ip_address].append(current_time)


def is_login_limited(ip_address: str) -> bool:
    """
    Check if the IP address has exceeded the maximum login attempts
    """
    if ip_address not in login_attempts:
        return False

    current_time = time.time()

    # Clean up old attempts
    login_attempts[ip_address] = [
        timestamp for timestamp in login_attempts[ip_address]
        if current_time - timestamp < LOGIN_ATTEMPT_WINDOW
    ]

    # Check if we're over the limit
    return len(login_attempts[ip_address]) >= MAX_LOGIN_ATTEMPTS


def log_activity(db: Session, username: str, action: str, details: dict = None, ip_address: str = None):
    """
    Log user activity for audit trail
    """
    activity = models.ActivityLog(
        username=username,
        action=action,
        details=details,
        ip_address=ip_address
    )
    db.add(activity)
    db.commit()


@router.post("/register", response_model=schemas.User)
def create_user(user: schemas.UserCreate, request: Request, db: Session = Depends(dependencies.get_db)):
    client_ip = request.client.host
    
    try:
        # Validate password strength
        is_valid, error_msg = security.validate_password_strength(user.password)
        if not is_valid:
            # VibeLogger: Registration failed - weak password
            vibe.log_user_registration(
                email=user.email,
                role="N/A",
                ip_address=client_ip,
                success=False
            )
            raise exceptions.PasswordValidationException(detail=error_msg)

        # Check if user already exists
        db_user = db.query(models.User).filter(models.User.email == user.email).first()
        if db_user:
            # VibeLogger: Registration failed - duplicate user
            vibe.log_user_registration(
                email=user.email,
                role="N/A",
                ip_address=client_ip,
                success=False
            )
            raise exceptions.UserAlreadyExistsException()

        hashed_password = security.get_password_hash(user.password)
        db_user = models.User(
            email=user.email,
            hashed_password=hashed_password,
            role=user.role.value if user.role else models.UserRole.USER.value
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        # Log registration (database)
        log_activity(
            db=db,
            username=user.email,
            action="user_registered",
            details={"success": True},
            ip_address=client_ip
        )
        
        # VibeLogger: Registration successful
        vibe.log_user_registration(
            email=user.email,
            role=user.role.value if user.role else models.UserRole.USER.value,
            ip_address=client_ip,
            success=True
        )

        return db_user
    
    except (exceptions.PasswordValidationException, exceptions.UserAlreadyExistsException):
        raise
    except Exception as e:
        # VibeLogger: Unexpected error
        vibe.log_security_event(
            event_type="registration_error",
            username=user.email,
            ip_address=client_ip,
            details={"error": str(e)},
            severity="high"
        )
        raise


@router.post("/token", response_model=schemas.Token)
async def login_for_access_token(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(dependencies.get_db)
):
    start_time = time.time()
    client_ip = request.client.host

    # VibeLogger: Authentication start
    vibe.log_auth_start(
        username=form_data.username,
        ip_address=client_ip,
        auth_method="password"
    )

    # Check rate limiting
    if is_login_limited(client_ip):
        attempts = len(login_attempts.get(client_ip, []))
        # VibeLogger: Rate limit exceeded
        vibe.log_rate_limit_exceeded(
            ip_address=client_ip,
            endpoint="/token",
            attempts=attempts,
            window_minutes=LOGIN_ATTEMPT_WINDOW // 60
        )
        raise exceptions.RateLimitException()

    # Find user in database
    user = db.query(models.User).filter(models.User.email == form_data.username).first()

    # Check if user is locked
    if user and user.locked_until and user.locked_until > datetime.utcnow():
        # VibeLogger: Account locked
        vibe.log_auth_failure(
            username=form_data.username,
            ip_address=client_ip,
            reason="account_locked",
            remaining_attempts=0
        )
        raise exceptions.UserLockedException()

    # Validate credentials
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        if user:
            # Increment failed attempts
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
                user.locked_until = datetime.utcnow() + timedelta(minutes=30)  # Lock for 30 mins
                # VibeLogger: Account locked due to failed attempts
                vibe.log_account_locked(
                    username=form_data.username,
                    ip_address=client_ip,
                    lock_duration_minutes=30,
                    failed_attempts=user.failed_login_attempts
                )
            db.commit()

        # Record failed attempt for rate limiting
        record_failed_login_attempt(client_ip)

        # Log failed login attempt (database)
        log_activity(
            db=db,
            username=form_data.username,
            action="login_failed",
            details={"reason": "invalid_credentials", "ip": client_ip},
            ip_address=client_ip
        )

        # VibeLogger: Authentication failed
        remaining = MAX_LOGIN_ATTEMPTS - (user.failed_login_attempts if user else 0)
        vibe.log_auth_failure(
            username=form_data.username,
            ip_address=client_ip,
            reason="invalid_credentials",
            remaining_attempts=max(0, remaining)
        )

        raise exceptions.InvalidCredentialsException()

    # Reset failed login attempts on successful login
    if user.failed_login_attempts > 0:
        user.failed_login_attempts = 0
        user.locked_until = None
        db.commit()

    # Check if MFA is required but user doesn't have it enabled
    # For now, we return the regular token, but we could add MFA requirement logic here
    # In a full implementation, you'd redirect to an MFA verification step

    # Create access and refresh tokens
    access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )

    refresh_token_expires = timedelta(days=security.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_token = security.create_refresh_token(
        data={"sub": user.email}, expires_delta=refresh_token_expires
    )

    # Log successful login
    log_activity(
        db=db,
        username=user.email,
        action="login_success",
        details={"success": True, "ip": client_ip},
        ip_address=client_ip
    )

    # VibeLogger: Authentication successful
    duration_ms = int((time.time() - start_time) * 1000)
    vibe.log_auth_success(
        username=user.email,
        ip_address=client_ip,
        duration_ms=duration_ms,
        token_expires_in=security.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


# Separate MFA-enabled login endpoints
@router.post("/mfa/login", response_model=dict)
async def mfa_login_start(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(dependencies.get_db)
):
    """
    Start MFA login process - verify password first, then return session token for MFA step
    """
    start_time = time.time()
    client_ip = request.client.host

    # VibeLogger: MFA authentication start
    vibe.log_auth_start(
        username=form_data.username,
        ip_address=client_ip,
        auth_method="password+mfa"
    )

    # Check rate limiting
    if is_login_limited(client_ip):
        attempts = len(login_attempts.get(client_ip, []))
        # VibeLogger: Rate limit exceeded
        vibe.log_rate_limit_exceeded(
            ip_address=client_ip,
            endpoint="/mfa/login",
            attempts=attempts,
            window_minutes=LOGIN_ATTEMPT_WINDOW // 60
        )
        raise exceptions.RateLimitException()

    # Find user in database
    user = db.query(models.User).filter(models.User.email == form_data.username).first()

    # Check if user is locked
    if user and user.locked_until and user.locked_until > datetime.utcnow():
        # VibeLogger: Account locked
        vibe.log_auth_failure(
            username=form_data.username,
            ip_address=client_ip,
            reason="account_locked",
            remaining_attempts=0
        )
        raise exceptions.UserLockedException()

    # Validate credentials
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        if user:
            # Increment failed attempts
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
                user.locked_until = datetime.utcnow() + timedelta(minutes=30)  # Lock for 30 mins
                # VibeLogger: Account locked due to failed attempts
                vibe.log_account_locked(
                    username=form_data.username,
                    ip_address=client_ip,
                    lock_duration_minutes=30,
                    failed_attempts=user.failed_login_attempts
                )
            db.commit()

        # Record failed attempt for rate limiting
        record_failed_login_attempt(client_ip)

        # Log failed login attempt (database)
        log_activity(
            db=db,
            username=form_data.username,
            action="mfa_login_failed",
            details={"reason": "invalid_credentials", "ip": client_ip},
            ip_address=client_ip
        )

        # VibeLogger: Authentication failed
        remaining = MAX_LOGIN_ATTEMPTS - (user.failed_login_attempts if user else 0)
        vibe.log_auth_failure(
            username=form_data.username,
            ip_address=client_ip,
            reason="invalid_credentials",
            remaining_attempts=max(0, remaining)
        )

        raise exceptions.InvalidCredentialsException()

    # Check if user has MFA enabled
    if not user.mfa_enabled or not user.mfa_secret:
        # If MFA is required but not set up, return an error
        # Or proceed with regular authentication if MFA is optional
        # For now, we'll allow login without MFA if it's not enabled
        access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = security.create_access_token(
            data={"sub": user.email}, expires_delta=access_token_expires
        )

        refresh_token_expires = timedelta(days=security.REFRESH_TOKEN_EXPIRE_DAYS)
        refresh_token = security.create_refresh_token(
            data={"sub": user.email}, expires_delta=refresh_token_expires
        )

        # Reset failed login attempts and update last login
        if user.failed_login_attempts > 0:
            user.failed_login_attempts = 0
            user.locked_until = None
        user.last_login = datetime.utcnow()
        db.commit()

        # Log successful login
        log_activity(
            db=db,
            username=user.email,
            action="mfa_login_success_no_mfa",
            details={"success": True, "ip": client_ip},
            ip_address=client_ip
        )

        # VibeLogger: Authentication successful (without MFA)
        duration_ms = int((time.time() - start_time) * 1000)
        vibe.log_auth_success(
            username=user.email,
            ip_address=client_ip,
            duration_ms=duration_ms,
            token_expires_in=security.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "mfa_required": False
        }

    # If MFA is enabled, we need to complete the second factor
    # Generate a short-lived session token that's valid only for MFA completion
    import uuid
    session_id = str(uuid.uuid4())

    # In a real application, you would store this in a cache (like Redis) with expiry
    # For prototyping, we'll just store it in a shared dictionary
    mfa_login_sessions[session_id] = {
        "user_id": user.id,
        "expires_at": datetime.utcnow() + timedelta(minutes=5)  # 5 minute expiry
    }

    # Log MFA start
    log_activity(
        db=db,
        username=user.email,
        action="mfa_verification_start",
        details={"success": True, "ip": client_ip},
        ip_address=client_ip
    )

    # VibeLogger: MFA verification start
    vibe.log(
        event_type="auth.mfa.start",
        action="mfa_verification_started",
        metadata={
            "user_id": user.id,
            "email": user.email,
            "session_id": session_id
        },
        human_note=f"MFA検証開始: {user.email}",
        ai_todo="verify_mfa_token,complete_authentication"
    )

    return {
        "session_id": session_id,
        "mfa_required": True,
        "message": "MFA verification required"
    }


@router.post("/mfa/login/verify", response_model=schemas.Token)
async def mfa_login_verify(
    request: Request,
    mfa_verify: schemas.MFAVerify,
    db: Session = Depends(dependencies.get_db)
):
    """
    Complete MFA login process - verify the MFA token and issue final access tokens
    """
    session_id = request.headers.get("X-Session-ID")
    if not session_id:
        raise exceptions.AuthException(detail="Session ID not provided", status_code=400)

    # Check if we have a pending session in the shared storage
    # Use the shared global storage instead of function attributes
    pending_session = mfa_login_sessions.get(session_id)
    
    if not pending_session or pending_session["expires_at"] < datetime.utcnow():
        raise exceptions.AuthException(detail="Invalid or expired session", status_code=400)

    # Get the user
    user = db.query(models.User).filter(models.User.id == pending_session["user_id"]).first()
    if not user or not user.mfa_enabled or not user.mfa_secret:
        raise exceptions.AuthException(detail="User not found or MFA not enabled", status_code=400)

    # Verify MFA token
    if not security.verify_mfa_token(user.mfa_secret, mfa_verify.totp_code):
        # Log failed MFA attempt
        log_activity(
            db=db,
            username=user.email,
            action="mfa_verification_failed",
            details={"success": False, "ip": request.client.host},
            ip_address=request.client.host
        )

        # VibeLogger: MFA verification failed
        vibe.log(
            event_type="auth.mfa.failed",
            action="mfa_verification_failed",
            metadata={
                "session_id": session_id,
                "user_id": user.id,
                "email": user.email
            },
            human_note=f"MFA検証失敗: {user.email}",
            ai_todo="log_security_event,alert_if_suspicious"
        )

        raise exceptions.AuthException(detail="Invalid MFA token", status_code=401)

    # Create access and refresh tokens
    access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )

    refresh_token_expires = timedelta(days=security.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_token = security.create_refresh_token(
        data={"sub": user.email}, expires_delta=refresh_token_expires
    )

    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()

    # Remove the pending session
    if session_id in mfa_login_sessions:
        del mfa_login_sessions[session_id]

    # Log successful MFA login
    log_activity(
        db=db,
        username=user.email,
        action="mfa_login_success",
        details={"success": True, "ip": request.client.host},
        ip_address=request.client.host
    )

    # VibeLogger: MFA authentication successful
    duration_ms = int((time.time()) * 1000)  # We don't have start time here
    vibe.log_auth_success(
        username=user.email,
        ip_address=request.client.host,
        duration_ms=duration_ms,
        token_expires_in=security.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/refresh", response_model=schemas.Token)
async def refresh_access_token(
    refresh_token: schemas.RefreshToken,
    db: Session = Depends(dependencies.get_db)
):
    try:
        payload = security.verify_refresh_token(refresh_token.refresh_token)
        email: str = payload.get("sub")

        if email is None:
            raise exceptions.InvalidTokenException()

        user = db.query(models.User).filter(models.User.email == email).first()
        if user is None:
            raise exceptions.InvalidTokenException()

        # Create new access and refresh tokens
        access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = security.create_access_token(
            data={"sub": user.email}, expires_delta=access_token_expires
        )

        # Optionally, create a new refresh token as well
        refresh_token_expires = timedelta(days=security.REFRESH_TOKEN_EXPIRE_DAYS)
        new_refresh_token = security.create_refresh_token(
            data={"sub": user.email}, expires_delta=refresh_token_expires
        )
        
        # VibeLogger: Token refresh
        vibe.log_token_refresh(
            username=user.email,
            token_type="access+refresh",
            expires_in=security.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

        return {
            "access_token": access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }
    except Exception:
        raise exceptions.InvalidTokenException()


@router.post("/logout")
async def logout(
    current_user: models.User = Depends(dependencies.get_current_active_user),
    db: Session = Depends(dependencies.get_db)
):
    # Log logout event
    log_activity(
        db=db,
        username=current_user.email,
        action="logout",
        details={"success": True}
    )
    return {"message": "Successfully logged out"}


@router.get("/users/me", response_model=schemas.User)
async def read_users_me(current_user: models.User = Depends(dependencies.get_current_active_user)):
    return current_user


@router.put("/users/me", response_model=schemas.User)
async def update_user_profile(
    user_update: schemas.UserUpdate,
    current_user: models.User = Depends(dependencies.get_current_active_user),
    db: Session = Depends(dependencies.get_db)
):
    # Only allow updating email and active status for self
    if user_update.email is not None:
        current_user.email = user_update.email
    if user_update.is_active is not None:
        # Only the user themselves can change their active status if they have permission
        current_user.is_active = user_update.is_active

    db.commit()
    db.refresh(current_user)

    # Log profile update
    log_activity(
        db=db,
        username=current_user.email,
        action="profile_updated",
        details={"updated_fields": user_update.dict(exclude_unset=True)}
    )

    return current_user


@router.post("/change-password")
async def change_password(
    password_change: schemas.PasswordChange,
    current_user: models.User = Depends(dependencies.get_current_active_user),
    db: Session = Depends(dependencies.get_db)
):
    # Verify current password
    if not security.verify_password(password_change.current_password, current_user.hashed_password):
        raise exceptions.PasswordMismatchException()

    # Validate new password strength
    is_valid, error_msg = security.validate_password_strength(password_change.new_password)
    if not is_valid:
        raise exceptions.PasswordValidationException(detail=error_msg)

    # Update password
    current_user.hashed_password = security.get_password_hash(password_change.new_password)
    db.commit()

    # Log password change
    log_activity(
        db=db,
        username=current_user.email,
        action="password_changed",
        details={"success": True}
    )

    return {"message": "Password changed successfully"}


@router.post("/password-reset-request")
async def request_password_reset(
    reset_request: schemas.PasswordResetRequest,
    request: Request,
    db: Session = Depends(dependencies.get_db)
):
    user = db.query(models.User).filter(models.User.email == reset_request.email).first()

    # Always generate token and send response to prevent user enumeration
    # but only actually send email/update database if user exists
    if user:
        # Generate password reset token
        reset_token = security.create_password_reset_token(user.email)

        # Log reset request
        log_activity(
            db=db,
            username=user.email,
            action="password_reset_requested",
            details={"ip": request.client.host}
        )

        # In a real application, you would send an email with the reset token here
        # For security, we don't return the actual token in the response

    # Always return the same response regardless of whether user exists to prevent enumeration
    return {"message": "Password reset email sent"}


@router.post("/password-reset")
async def reset_password(
    password_reset: schemas.PasswordReset,
    db: Session = Depends(dependencies.get_db)
):
    # Verify the reset token
    email = security.verify_password_reset_token(password_reset.token)

    if not email:
        raise exceptions.InvalidTokenException(detail="Invalid or expired password reset token")

    # Find user by email
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise exceptions.InvalidTokenException(detail="User not found")

    # Validate new password strength
    is_valid, error_msg = security.validate_password_strength(password_reset.new_password)
    if not is_valid:
        raise exceptions.PasswordValidationException(detail=error_msg)

    # Update password
    user.hashed_password = security.get_password_hash(password_reset.new_password)
    db.commit()

    # Log password reset
    log_activity(
        db=db,
        username=user.email,
        action="password_reset",
        details={"success": True}
    )

    return {"message": "Password reset successfully"}


@router.get("/activity-log", response_model=list[schemas.ActivityLog])
async def get_activity_log(
    current_user: models.User = Depends(dependencies.get_current_active_user),
    db: Session = Depends(dependencies.get_db)
):
    # Only admins can see all activity logs
    if current_user.role != models.UserRole.ADMIN:
        # Regular users can only see their own activity
        activities = db.query(models.ActivityLog).filter(
            models.ActivityLog.username == current_user.email
        ).order_by(models.ActivityLog.timestamp.desc()).limit(50).all()
    else:
        # Admins can see all activity logs
        activities = db.query(models.ActivityLog).order_by(
            models.ActivityLog.timestamp.desc()
        ).limit(100).all()

    return activities


@router.get("/users", response_model=list[schemas.User])
async def get_users(
    current_user: models.User = Depends(dependencies.require_role(models.UserRole.ADMIN)),
    db: Session = Depends(dependencies.get_db)
):
    users = db.query(models.User).all()
    return users


@router.put("/users/{user_id}", response_model=schemas.User)
async def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    current_user: models.User = Depends(dependencies.require_role(models.UserRole.ADMIN)),
    db: Session = Depends(dependencies.get_db)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Update allowed fields
    if user_update.email is not None:
        user.email = user_update.email
    if user_update.is_active is not None:
        user.is_active = user_update.is_active
    if user_update.role is not None:
        user.role = user_update.role.value
    if user_update.mfa_enabled is not None:
        user.mfa_enabled = user_update.mfa_enabled

    db.commit()
    db.refresh(user)

    # Log admin action
    log_activity(
        db=db,
        username=current_user.email,
        action="user_updated_by_admin",
        details={
            "target_user_id": user_id,
            "updated_fields": user_update.dict(exclude_unset=True)
        }
    )

    return user


# MFA (Multi-Factor Authentication) Routes
@router.post("/mfa/setup", response_model=dict)
async def setup_mfa(
    current_user: models.User = Depends(dependencies.get_current_active_user),
    db: Session = Depends(dependencies.get_db)
):
    """Setup MFA for the current user"""
    if current_user.mfa_enabled:
        raise exceptions.AuthException(detail="MFA is already enabled for this user")

    # Generate a new MFA secret
    secret = security.generate_mfa_secret()
    current_user.mfa_secret = secret

    # Generate backup codes
    backup_codes = security.generate_backup_codes()
    current_user.backup_codes = backup_codes

    db.commit()

    # Generate QR code URI for authenticator app
    qr_uri = security.get_mfa_qr_uri(current_user.email, secret)

    # VibeLogger: MFA setup started
    vibe.log(
        event_type="auth.mfa.setup_start",
        action="mfa_setup_initiated",
        metadata={
            "user_id": current_user.id,
            "email": current_user.email
        },
        human_note=f"MFAセットアップ開始: {current_user.email}",
        ai_todo="generate_secret,create_qr_code,provide_backup_codes"
    )

    return {
        "qr_uri": qr_uri,
        "secret": secret,
        "backup_codes": backup_codes
    }


@router.post("/mfa/enable", response_model=dict)
async def enable_mfa(
    mfa_setup: schemas.MFASetup,
    current_user: models.User = Depends(dependencies.get_current_active_user),
    db: Session = Depends(dependencies.get_db)
):
    """Enable MFA after user has configured their authenticator app"""
    if not current_user.mfa_secret:
        raise exceptions.AuthException(detail="MFA not properly set up. Please call /mfa/setup first.")

    if current_user.mfa_enabled:
        raise exceptions.AuthException(detail="MFA is already enabled for this user")

    # Verify the provided token
    if not security.verify_mfa_token(current_user.mfa_secret, mfa_setup.totp_code):
        # VibeLogger: MFA setup failed
        vibe.log_auth_failure(
            username=current_user.email,
            ip_address="N/A",
            reason="mfa_verification_failed"
        )
        raise exceptions.AuthException(detail="Invalid MFA token. Please try again.")

    # Enable MFA for the user
    current_user.mfa_enabled = True
    db.commit()

    # Log MFA enablement
    log_activity(
        db=db,
        username=current_user.email,
        action="mfa_enabled",
        details={"success": True}
    )

    # VibeLogger: MFA setup completed
    vibe.log(
        event_type="auth.mfa.enabled",
        action="mfa_enabled_successfully",
        metadata={
            "user_id": current_user.id,
            "email": current_user.email
        },
        human_note=f"MFA有効化完了: {current_user.email}",
        ai_todo="update_user_status,notify_user,log_security_event"
    )

    return {"message": "MFA enabled successfully"}


@router.post("/mfa/disable", response_model=dict)
async def disable_mfa(
    current_user: models.User = Depends(dependencies.get_current_active_user),
    db: Session = Depends(dependencies.get_db)
):
    """Disable MFA for the current user"""
    current_user.mfa_enabled = False
    current_user.mfa_secret = None
    current_user.backup_codes = None
    db.commit()

    # Log MFA disablement
    log_activity(
        db=db,
        username=current_user.email,
        action="mfa_disabled",
        details={"success": True}
    )

    # VibeLogger: MFA disabled
    vibe.log(
        event_type="auth.mfa.disabled",
        action="mfa_disabled_successfully",
        metadata={
            "user_id": current_user.id,
            "email": current_user.email
        },
        human_note=f"MFA無効化完了: {current_user.email}",
        ai_todo="update_user_status,notify_user,log_security_event"
    )

    return {"message": "MFA disabled successfully"}


@router.post("/mfa/verify", response_model=dict)
async def verify_mfa(
    mfa_verify: schemas.MFAVerify,
    current_user: models.User = Depends(dependencies.get_current_active_user),
    db: Session = Depends(dependencies.get_db)
):
    """Verify MFA token (used for testing purposes)"""
    if not current_user.mfa_enabled or not current_user.mfa_secret:
        raise exceptions.AuthException(detail="MFA is not enabled for this user")

    if security.verify_mfa_token(current_user.mfa_secret, mfa_verify.totp_code):
        # VibeLogger: MFA verified
        vibe.log(
            event_type="auth.mfa.verified",
            action="mfa_verification_success",
            metadata={
                "user_id": current_user.id,
                "email": current_user.email
            },
            human_note=f"MFA検証成功: {current_user.email}",
            ai_todo="continue_authentication,grant_access"
        )
        return {"message": "MFA verified successfully"}
    else:
        # VibeLogger: MFA verification failed
        vibe.log(
            event_type="auth.mfa.failed",
            action="mfa_verification_failed",
            metadata={
                "user_id": current_user.id,
                "email": current_user.email
            },
            human_note=f"MFA検証失敗: {current_user.email}",
            ai_todo="log_security_event,alert_if_suspicious"
        )
        raise exceptions.AuthException(detail="Invalid MFA token")


@router.post("/mfa/backup-verify", response_model=dict)
async def verify_mfa_backup(
    backup_verify: schemas.MFABackupVerify,
    current_user: models.User = Depends(dependencies.get_current_active_user),
    db: Session = Depends(dependencies.get_db)
):
    """Verify using a backup code"""
    if not current_user.mfa_enabled or not current_user.backup_codes:
        raise exceptions.AuthException(detail="MFA or backup codes are not available")

    if security.verify_backup_code(current_user.backup_codes, backup_verify.backup_code):
        # Remove the used backup code
        current_user.backup_codes = security.remove_used_backup_code(
            current_user.backup_codes,
            backup_verify.backup_code
        )
        db.commit()

        # VibeLogger: Backup code used
        vibe.log(
            event_type="auth.mfa.backup_used",
            action="backup_code_used_successfully",
            metadata={
                "user_id": current_user.id,
                "email": current_user.email,
                "backup_code": backup_verify.backup_code
            },
            human_note=f"バックアップコード使用: {current_user.email}",
            ai_todo="update_backup_codes,log_security_event,alert_user"
        )

        return {"message": "Backup code verified successfully"}
    else:
        # VibeLogger: Invalid backup code
        vibe.log(
            event_type="auth.mfa.backup_failed",
            action="backup_code_verification_failed",
            metadata={
                "user_id": current_user.id,
                "email": current_user.email,
                "backup_code": backup_verify.backup_code
            },
            human_note=f"バックアップコード検証失敗: {current_user.email}",
            ai_todo="log_security_event,alert_if_suspicious"
        )
        raise exceptions.AuthException(detail="Invalid backup code")
