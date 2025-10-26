"""
Multi-Factor Authentication API endpoints
"""
from fastapi import APIRouter, HTTPException, Form, Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from typing import Optional
from ..middleware.security import verify_token
from ..services.mfa_service import mfa_service
from ..services.audit_service import audit_service

router = APIRouter(prefix="/api/mfa", tags=["multi-factor-authentication"])
security = HTTPBearer()

def get_client_ip(request: Request) -> str:
    """Extract client IP with proxy support"""
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.headers.get("X-Real-IP", request.client.host if request.client else "unknown")

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current authenticated user"""
    return verify_token(credentials)

@router.post("/setup")
async def setup_mfa(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """
    Set up MFA for the current user
    """
    try:
        user_id = current_user.get("sub")
        user_email = current_user.get("email")
        ip_address = get_client_ip(request)

        # Check if MFA is already enabled
        mfa_status = await mfa_service.get_user_mfa_status(user_id)
        if mfa_status.get("mfa_enabled", False):
            raise HTTPException(
                status_code=400,
                detail="MFA is already enabled for this account"
            )

        # Set up MFA
        setup_data = await mfa_service.setup_mfa_for_user(
            user_id=user_id,
            user_email=user_email,
            ip_address=ip_address
        )

        return JSONResponse({
            "message": "MFA setup initiated",
            "setup_data": {
                "qr_code": setup_data["qr_code"],
                "manual_entry_key": setup_data["manual_entry_key"],
                "backup_codes": setup_data["backup_codes"],
                "instructions": setup_data["instructions"]
            },
            "next_step": "verify_setup"
        })

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="MFA setup failed")

@router.post("/verify-setup")
async def verify_mfa_setup(
    request: Request,
    secret: str = Form(...),
    verification_code: str = Form(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Verify MFA setup with TOTP code
    """
    try:
        user_id = current_user.get("sub")
        user_email = current_user.get("email")
        ip_address = get_client_ip(request)

        # Verify the setup
        is_valid = await mfa_service.verify_mfa_setup(
            user_id=user_id,
            user_email=user_email,
            secret=secret,
            verification_code=verification_code,
            ip_address=ip_address
        )

        if not is_valid:
            raise HTTPException(
                status_code=400,
                detail="Invalid verification code. Please try again."
            )

        return JSONResponse({
            "message": "MFA setup completed successfully",
            "mfa_enabled": True
        })

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="MFA verification failed")

@router.post("/verify")
async def verify_mfa_login(
    request: Request,
    verification_code: str = Form(...),
    backup_code: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Verify MFA during login process
    """
    try:
        user_id = current_user.get("sub")
        user_email = current_user.get("email")
        ip_address = get_client_ip(request)

        # Check MFA status
        mfa_status = await mfa_service.get_user_mfa_status(user_id)
        if not mfa_status.get("mfa_enabled", False):
            raise HTTPException(
                status_code=400,
                detail="MFA is not enabled for this account"
            )

        # Get user's MFA secret from database (placeholder)
        secret = await get_user_mfa_secret(user_id)
        if not secret:
            raise HTTPException(
                status_code=400,
                detail="MFA setup incomplete"
            )

        # Verify TOTP code or backup code
        if verification_code:
            # Verify TOTP
            is_valid = mfa_service.verify_totp(
                secret=secret,
                token=verification_code,
                user_id=user_id,
                user_email=user_email,
                ip_address=ip_address
            )
        elif backup_code:
            # Verify backup code
            backup_codes = mfa_service.backup_codes_cache.get(user_id, [])
            is_valid = mfa_service.verify_backup_code(
                backup_codes=backup_codes,
                provided_code=backup_code,
                user_id=user_id,
                user_email=user_email,
                ip_address=ip_address
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="Either verification code or backup code is required"
            )

        if not is_valid:
            raise HTTPException(
                status_code=401,
                detail="Invalid verification code"
            )

        await audit_service.log_authentication_event(
            "MFA_LOGIN_SUCCESS",
            success=True,
            user_id=user_id,
            user_email=user_email,
            user_role=current_user.get("role"),
            ip_address=ip_address
        )

        return JSONResponse({
            "message": "MFA verification successful",
            "verified": True
        })

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="MFA verification failed")

@router.post("/disable")
async def disable_mfa(
    request: Request,
    password: str = Form(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Disable MFA for the current user
    """
    try:
        user_id = current_user.get("sub")
        user_email = current_user.get("email")
        ip_address = get_client_ip(request)

        # Verify password before disabling MFA
        if not await verify_user_password(user_id, password):
            raise HTTPException(
                status_code=400,
                detail="Invalid password"
            )

        # Disable MFA
        success = await mfa_service.disable_mfa_for_user(
            user_id=user_id,
            user_email=user_email,
            performed_by_user_id=user_id,
            performed_by_email=user_email,
            ip_address=ip_address
        )

        if not success:
            raise HTTPException(
                status_code=500,
                detail="Failed to disable MFA"
            )

        return JSONResponse({
            "message": "MFA disabled successfully",
            "mfa_enabled": False
        })

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to disable MFA")

@router.get("/status")
async def get_mfa_status(
    current_user: dict = Depends(get_current_user)
):
    """
    Get MFA status for the current user
    """
    try:
        user_id = current_user.get("sub")

        status = await mfa_service.get_user_mfa_status(user_id)

        return JSONResponse({
            "mfa_enabled": status.get("mfa_enabled", False),
            "mfa_method": status.get("mfa_method"),
            "mfa_setup_date": status.get("mfa_setup_date"),
            "backup_codes_available": status.get("backup_codes_available", False),
            "can_setup_mfa": True  # All users can set up MFA
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to get MFA status")

@router.post("/regenerate-backup-codes")
async def regenerate_backup_codes(
    request: Request,
    password: str = Form(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Regenerate backup codes for MFA
    """
    try:
        user_id = current_user.get("sub")
        user_email = current_user.get("email")
        ip_address = get_client_ip(request)

        # Verify password before regenerating codes
        if not await verify_user_password(user_id, password):
            raise HTTPException(
                status_code=400,
                detail="Invalid password"
            )

        # Check MFA is enabled
        mfa_status = await mfa_service.get_user_mfa_status(user_id)
        if not mfa_status.get("mfa_enabled", False):
            raise HTTPException(
                status_code=400,
                detail="MFA is not enabled for this account"
            )

        # Generate new backup codes
        backup_codes = mfa_service.generate_backup_codes()
        mfa_service.backup_codes_cache[user_id] = backup_codes

        # Log backup code regeneration
        await audit_service.log_user_management_event(
            "MFA_BACKUP_CODES_REGENERATED",
            target_user_id=user_id,
            target_user_email=user_email,
            performed_by_user_id=user_id,
            performed_by_email=user_email,
            ip_address=ip_address,
            changes={"backup_codes_count": len(backup_codes)}
        )

        return JSONResponse({
            "message": "Backup codes regenerated successfully",
            "backup_codes": [code["code"] for code in backup_codes],
            "warning": "Save these codes in a secure location. Old codes are now invalid."
        })

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to regenerate backup codes")

# Helper functions

async def get_user_mfa_secret(user_id: str) -> Optional[str]:
    """Get user's MFA secret from database"""
    try:
        import sqlite3
        conn = sqlite3.connect("test_bouncer.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT secret_hash FROM mfa_secrets WHERE user_id = ? AND enabled = TRUE",
            (user_id,)
        )

        result = cursor.fetchone()
        conn.close()

        if result:
            # In production, you would decrypt the secret here
            # For now, return a placeholder
            return "placeholder_secret_hash"

        return None

    except Exception as e:
        return None

async def verify_user_password(user_id: str, password: str) -> bool:
    """Verify user password (placeholder)"""
    try:
        import sqlite3
        conn = sqlite3.connect("test_bouncer.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT password_hash FROM users WHERE id = ?",
            (user_id,)
        )

        result = cursor.fetchone()
        conn.close()

        if result:
            import bcrypt
            password_bytes = password.encode('utf-8')
            hash_bytes = result[0].encode('utf-8')
            return bcrypt.checkpw(password_bytes, hash_bytes)

        return False

    except Exception as e:
        return False