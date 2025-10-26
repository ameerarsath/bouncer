"""
Enhanced authentication API with enterprise security features
"""
from fastapi import APIRouter, HTTPException, Form, Request, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
import bcrypt
import jwt
import asyncio
from ..core.config import settings
from ..middleware.security import verify_token
from ..services.audit_service import audit_service, AuditEventType

router = APIRouter(prefix="/api/auth", tags=["authentication"])
security = HTTPBearer()

# In-memory session store (use Redis in production)
session_store: Dict[str, Dict[str, Any]] = {}
failed_login_attempts: Dict[str, int] = {}
account_lockouts: Dict[str, datetime] = {}

@router.post("/login")
async def enhanced_login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    remember_me: Optional[bool] = Form(False)
):
    """
    Enhanced login with rate limiting, audit logging, and security features
    """
    client_ip = get_client_ip(request)

    # Check account lockout
    if is_account_locked(client_ip):
        await audit_service.log_security_event(
            "LOGIN_BLOCKED",
            user_email=username,
            ip_address=client_ip,
            details={"reason": "account_locked"}
        )
        raise HTTPException(
            status_code=429,
            detail="Account temporarily locked due to multiple failed attempts"
        )

    try:
        # Get user from database
        user = await get_user_from_db(username)

        if not user:
            await handle_failed_login(client_ip, username, "User not found")
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        # Verify password
        if not verify_password(password, user["password_hash"]):
            await handle_failed_login(client_ip, username, "Invalid password", user["id"])
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        # Check if user is active
        if not user["is_active"]:
            await audit_service.log_authentication_event(
                "LOGIN_FAILED",
                success=False,
                user_id=user["id"],
                user_email=user["email"],
                user_role=user["role"],
                ip_address=client_ip,
                failure_reason="Account deactivated"
            )
            raise HTTPException(
                status_code=401,
                detail="Account is deactivated"
            )

        # Clear failed attempts on successful login
        if client_ip in failed_login_attempts:
            del failed_login_attempts[client_ip]
        if client_ip in account_lockouts:
            del account_lockouts[client_ip]

        # Create JWT tokens
        token_data = create_token_data(user, remember_me)
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(user["id"])

        # Store session
        session_id = store_session(access_token, user, client_ip)

        # Log successful authentication
        await audit_service.log_authentication_event(
            "LOGIN_SUCCESS",
            success=True,
            user_id=user["id"],
            user_email=user["email"],
            user_role=user["role"],
            ip_address=client_ip
        )

        response = JSONResponse({
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": get_token_expiry(remember_me),
            "session_id": session_id,
            "user": {
                "id": user["id"],
                "email": user["email"],
                "first_name": user["first_name"],
                "last_name": user["last_name"],
                "role": user["role"],
                "is_active": user["is_active"],
                "is_verified": user.get("is_verified", True),
                "created_at": user.get("created_at", "2024-01-01T00:00:00"),
                "permissions": get_user_permissions(user["role"])
            }
        })

        # Set secure cookies
        set_secure_cookies(response, access_token, refresh_token, session_id, remember_me)

        return response

    except HTTPException:
        raise
    except Exception as e:
        await audit_service.log_security_event(
            "LOGIN_ERROR",
            user_email=username,
            ip_address=client_ip,
            details={"error": str(e)}
        )
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/refresh")
async def refresh_token(
    request: Request,
    refresh_token: str = Form(...)
):
    """
    Refresh access token using refresh token
    """
    client_ip = get_client_ip(request)

    try:
        # Verify refresh token
        payload = jwt.decode(refresh_token, settings.secret_key, algorithms=[settings.algorithm])
        user_id = payload.get("sub")
        token_type = payload.get("type")

        if token_type != "refresh" or not user_id:
            raise HTTPException(status_code=401, detail="Invalid refresh token")

        # Get user data
        user = await get_user_by_id(user_id)
        if not user or not user["is_active"]:
            raise HTTPException(status_code=401, detail="User not found or inactive")

        # Create new access token
        token_data = create_token_data(user)
        access_token = create_access_token(token_data)

        # Log token refresh
        await audit_service.log_authentication_event(
            "TOKEN_REFRESHED",
            success=True,
            user_id=user["id"],
            user_email=user["email"],
            user_role=user["role"],
            ip_address=client_ip
        )

        return JSONResponse({
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60
        })

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Refresh token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

@router.post("/logout")
async def logout(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Enhanced logout with session cleanup and audit logging
    """
    try:
        payload = verify_token(credentials)
        client_ip = get_client_ip(request)
        user_id = payload.get("sub")

        # Remove session
        token = credentials.credentials
        if token in session_store:
            del session_store[token]

        # Log logout
        await audit_service.log_authentication_event(
            "LOGOUT",
            success=True,
            user_id=user_id,
            user_email=payload.get("email"),
            user_role=payload.get("role"),
            ip_address=client_ip
        )

        response = JSONResponse({"message": "Successfully logged out"})

        # Clear secure cookies
        response.delete_cookie(key="access_token")
        response.delete_cookie(key="refresh_token")
        response.delete_cookie(key="session_id")

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail="Logout failed")

@router.get("/verify")
async def verify_token_endpoint(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Verify token and return user information
    """
    try:
        payload = verify_token(credentials)
        client_ip = get_client_ip(request)

        # Log token verification
        await audit_service.log_authorization_event(
            "TOKEN_VERIFIED",
            resource="/api/auth/verify",
            user_id=payload.get("sub"),
            user_email=payload.get("email"),
            user_role=payload.get("role"),
            ip_address=client_ip,
            granted=True
        )

        return JSONResponse({
            "valid": True,
            "user": {
                "id": payload.get("sub"),
                "email": payload.get("email"),
                "role": payload.get("role"),
                "exp": payload.get("exp")
            }
        })

    except Exception as e:
        await audit_service.log_authorization_event(
            "TOKEN_VERIFICATION_FAILED",
            resource="/api/auth/verify",
            ip_address=get_client_ip(request),
            granted=False,
            details={"error": str(e)}
        )
        raise HTTPException(status_code=401, detail="Invalid token")

@router.post("/change-password")
async def change_password(
    request: Request,
    current_password: str = Form(...),
    new_password: str = Form(...),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Change password with validation and audit logging
    """
    try:
        payload = verify_token(credentials)
        user_id = payload.get("sub")
        client_ip = get_client_ip(request)

        # Validate new password
        if not validate_password_strength(new_password):
            raise HTTPException(
                status_code=400,
                detail="Password does not meet security requirements"
            )

        # Get current user data
        user = await get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Verify current password
        if not verify_password(current_password, user["password_hash"]):
            await audit_service.log_security_event(
                "PASSWORD_CHANGE_FAILED",
                user_id=user_id,
                user_email=user["email"],
                ip_address=client_ip,
                details={"reason": "current_password_invalid"}
            )
            raise HTTPException(status_code=400, detail="Current password is incorrect")

        # Hash new password
        new_password_hash = hash_password(new_password)

        # Update password in database
        await update_user_password(user_id, new_password_hash)

        # Log password change
        await audit_service.log_configuration_change(
            "PASSWORD_CHANGED",
            "user_password",
            "********",
            "********",
            user_id=user_id,
            user_email=user["email"],
            ip_address=client_ip
        )

        return JSONResponse({"message": "Password changed successfully"})

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Password change failed")

# Helper functions

def get_client_ip(request: Request) -> str:
    """Extract client IP with proxy support"""
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.headers.get("X-Real-IP", request.client.host if request.client else "unknown")

def is_account_locked(ip_address: str) -> bool:
    """Check if IP address is locked due to failed attempts"""
    if ip_address in account_lockouts:
        lockout_time = account_lockouts[ip_address]
        if datetime.now(timezone.utc) < lockout_time:
            return True
        else:
            # Lockout expired, remove it
            del account_lockouts[ip_address]
    return False

async def handle_failed_login(ip_address: str, email: str, reason: str, user_id: Optional[str] = None):
    """Handle failed login attempt"""
    failed_login_attempts[ip_address] = failed_login_attempts.get(ip_address, 0) + 1

    # Log failed attempt
    await audit_service.log_authentication_event(
        "LOGIN_FAILED",
        success=False,
        user_id=user_id,
        user_email=email,
        ip_address=ip_address,
        failure_reason=reason
    )

    # Check if should lock account
    if failed_login_attempts[ip_address] >= settings.rate_limit_attempts:
        lockout_time = datetime.now(timezone.utc) + timedelta(minutes=settings.rate_limit_window_minutes)
        account_lockouts[ip_address] = lockout_time

        await audit_service.log_security_event(
            "ACCOUNT_LOCKED",
            user_email=email,
            ip_address=ip_address,
            details={
                "failed_attempts": failed_login_attempts[ip_address],
                "lockout_duration": settings.rate_limit_window_minutes
            }
        )

async def get_user_from_db(email: str) -> Optional[Dict[str, Any]]:
    """Get user from database (placeholder - implement with actual DB query)"""
    import sqlite3
    conn = sqlite3.connect("test_bouncer.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT users.id, users.email, users.password_hash, users.first_name,
               users.last_name, users.is_active, roles.name as role_name
        FROM users
        JOIN roles ON users.role_id = roles.id
        WHERE users.email = ?
    """, (email,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "id": result[0],
            "email": result[1],
            "password_hash": result[2],
            "first_name": result[3],
            "last_name": result[4],
            "is_active": result[5],
            "role": result[6]
        }
    return None

async def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    """Get user by ID (placeholder - implement with actual DB query)"""
    import sqlite3
    conn = sqlite3.connect("test_bouncer.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT users.id, users.email, users.password_hash, users.first_name,
               users.last_name, users.is_active, roles.name as role_name
        FROM users
        JOIN roles ON users.role_id = roles.id
        WHERE users.id = ?
    """, (user_id,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "id": result[0],
            "email": result[1],
            "password_hash": result[2],
            "first_name": result[3],
            "last_name": result[4],
            "is_active": result[5],
            "role": result[6]
        }
    return None

def verify_password(password: str, password_hash: str) -> bool:
    """Verify password against hash"""
    password_bytes = password.encode('utf-8')
    hash_bytes = password_hash.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hash_bytes)

def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def create_token_data(user: Dict[str, Any], remember_me: bool = False) -> Dict[str, Any]:
    """Create token payload"""
    return {
        "sub": user["id"],
        "email": user["email"],
        "role": user["role"],
        "first_name": user["first_name"],
        "last_name": user["last_name"],
        "iat": datetime.now(timezone.utc),
        "iss": "SecureGuard Enterprise"
    }

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)

    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt

def create_refresh_token(user_id: str) -> str:
    """Create JWT refresh token"""
    expire = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
    to_encode = {
        "sub": user_id,
        "exp": expire,
        "type": "refresh",
        "iat": datetime.now(timezone.utc),
        "iss": "SecureGuard Enterprise"
    }
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt

def get_token_expiry(remember_me: bool) -> int:
    """Get token expiry time in seconds"""
    if remember_me:
        return settings.refresh_token_expire_days * 24 * 3600
    return settings.access_token_expire_minutes * 60

def store_session(access_token: str, user: Dict[str, Any], ip_address: str) -> str:
    """Store session information"""
    import hashlib
    session_id = hashlib.sha256(f"{access_token}{ip_address}".encode()).hexdigest()

    session_store[access_token] = {
        "session_id": session_id,
        "user_id": user["id"],
        "user_email": user["email"],
        "user_role": user["role"],
        "ip_address": ip_address,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    return session_id

def set_secure_cookies(response: JSONResponse, access_token: str, refresh_token: str, session_id: str, remember_me: bool):
    """Set secure HTTP-only cookies"""
    max_age = settings.refresh_token_expire_days * 24 * 3600 if remember_me else settings.access_token_expire_minutes * 60

    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=max_age,
        httponly=True,
        secure=True,
        samesite="strict"
    )

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        max_age=settings.refresh_token_expire_days * 24 * 3600,
        httponly=True,
        secure=True,
        samesite="strict"
    )

    response.set_cookie(
        key="session_id",
        value=session_id,
        max_age=max_age,
        httponly=True,
        secure=True,
        samesite="strict"
    )

def get_user_permissions(role: str) -> list:
    """Get user permissions based on role"""
    permissions_map = {
        "admin": [
            "read_all_users", "create_users", "update_users", "delete_users",
            "read_all_bookings", "create_bookings", "update_bookings", "delete_bookings",
            "manage_system", "view_audit_logs", "configure_system"
        ],
        "bouncer": [
            "read_own_profile", "update_own_profile", "read_all_bookings",
            "update_bookings", "manage_venues", "view_events"
        ],
        "user": [
            "read_own_profile", "update_own_profile", "read_own_bookings",
            "create_bookings", "update_own_bookings", "delete_own_bookings"
        ]
    }
    return permissions_map.get(role, [])

def validate_password_strength(password: str) -> bool:
    """Validate password meets security requirements"""
    if len(password) < settings.password_min_length:
        return False

    if settings.password_require_uppercase and not any(c.isupper() for c in password):
        return False

    if settings.password_require_lowercase and not any(c.islower() for c in password):
        return False

    if settings.password_require_numbers and not any(c.isdigit() for c in password):
        return False

    if settings.password_require_symbols and not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        return False

    return True

async def update_user_password(user_id: str, new_password_hash: str):
    """Update user password in database (placeholder)"""
    import sqlite3
    conn = sqlite3.connect("test_bouncer.db")
    cursor = conn.cursor()

    cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_password_hash, user_id))
    conn.commit()
    conn.close()