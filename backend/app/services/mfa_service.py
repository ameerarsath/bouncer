"""
Multi-Factor Authentication (MFA) service for enterprise security
"""
import pyotp
import qrcode
import io
import base64
from typing import Dict, Any, Optional
from datetime import datetime, timezone, timedelta
import secrets
import logging
from ..core.config import settings
from ..services.audit_service import audit_service, AuditEventType

logger = logging.getLogger(__name__)

class MFAService:
    """Multi-Factor Authentication service"""

    def __init__(self):
        self.totp_issuer = settings.app_name
        self.backup_codes_cache = {}  # In production, use Redis/database

    def generate_secret(self) -> str:
        """Generate a new TOTP secret"""
        return pyotp.random_base32()

    def generate_qr_code(self, user_email: str, secret: str) -> str:
        """Generate QR code for TOTP setup"""
        # Create provisioning URI
        totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
            name=user_email,
            issuer_name=self.totp_issuer
        )

        # Generate QR code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(totp_uri)
        qr.make(fit=True)

        # Convert to base64 string
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        qr_base64 = base64.b64encode(buffer.getvalue()).decode()

        return f"data:image/png;base64,{qr_base64}"

    def verify_totp(self, secret: str, token: str, user_id: Optional[str] = None,
                   user_email: Optional[str] = None, ip_address: Optional[str] = None) -> bool:
        """Verify TOTP token"""
        try:
            totp = pyotp.TOTP(secret)
            is_valid = totp.verify(token, valid_window=1)  # Allow 1 step tolerance

            # Log verification attempt
            if user_id:
                audit_service.log_authentication_event(
                    "MFA_TOTP_VERIFICATION",
                    success=is_valid,
                    user_id=user_id,
                    user_email=user_email,
                    ip_address=ip_address,
                    failure_reason="Invalid token" if not is_valid else None
                )

            return is_valid

        except Exception as e:
            logger.error(f"TOTP verification error: {e}")
            if user_id:
                audit_service.log_security_event(
                    "MFA_VERIFICATION_ERROR",
                    user_id=user_id,
                    user_email=user_email,
                    ip_address=ip_address,
                    details={"error": str(e)}
                )
            return False

    def generate_backup_codes(self, count: int = 10) -> list:
        """Generate backup codes for MFA"""
        codes = []
        for _ in range(count):
            code = secrets.token_hex(4).upper()  # 8-character hex code
            codes.append({
                "code": code,
                "hash": self._hash_backup_code(code),
                "used": False,
                "created_at": datetime.now(timezone.utc).isoformat()
            })
        return codes

    def verify_backup_code(self, backup_codes: list, provided_code: str,
                          user_id: Optional[str] = None, user_email: Optional[str] = None,
                          ip_address: Optional[str] = None) -> bool:
        """Verify backup code"""
        try:
            provided_hash = self._hash_backup_code(provided_code.upper())

            for code_data in backup_codes:
                if (code_data["hash"] == provided_hash and
                    not code_data.get("used", False)):

                    # Mark code as used
                    code_data["used"] = True
                    code_data["used_at"] = datetime.now(timezone.utc).isoformat()

                    # Log backup code usage
                    if user_id:
                        audit_service.log_authentication_event(
                            "MFA_BACKUP_CODE_USED",
                            success=True,
                            user_id=user_id,
                            user_email=user_email,
                            ip_address=ip_address
                        )

                    return True

            # Log failed backup code attempt
            if user_id:
                audit_service.log_authentication_event(
                    "MFA_BACKUP_CODE_FAILED",
                    success=False,
                    user_id=user_id,
                    user_email=user_email,
                    ip_address=ip_address,
                    failure_reason="Invalid or already used backup code"
                )

            return False

        except Exception as e:
            logger.error(f"Backup code verification error: {e}")
            return False

    def _hash_backup_code(self, code: str) -> str:
        """Hash backup code for secure storage"""
        import hashlib
        return hashlib.sha256(code.encode()).hexdigest()

    def is_mfa_required(self, user_role: str, ip_address: Optional[str] = None) -> bool:
        """Check if MFA is required for user"""
        # Always require MFA for admin users
        if user_role.lower() == "admin":
            return True

        # Check if MFA is globally enabled
        if not settings.get("ENABLE_MFA", False):
            return False

        # Could add more logic here based on risk assessment
        # e.g., new IP address, suspicious activity, etc.
        return False

    async def setup_mfa_for_user(self, user_id: str, user_email: str,
                                ip_address: Optional[str] = None) -> Dict[str, Any]:
        """Set up MFA for a user"""
        try:
            # Generate secret
            secret = self.generate_secret()

            # Generate backup codes
            backup_codes = self.generate_backup_codes()

            # Store in cache (in production, use database)
            self.backup_codes_cache[user_id] = backup_codes

            # Generate QR code
            qr_code = self.generate_qr_code(user_email, secret)

            # Log MFA setup
            await audit_service.log_user_management_event(
                "MFA_ENABLED",
                target_user_id=user_id,
                target_user_email=user_email,
                performed_by_user_id=user_id,
                performed_by_email=user_email,
                ip_address=ip_address,
                changes={"mfa_method": "totp", "backup_codes_count": len(backup_codes)}
            )

            return {
                "secret": secret,
                "qr_code": qr_code,
                "backup_codes": [code["code"] for code in backup_codes],
                "manual_entry_key": secret,
                "instructions": {
                    "step1": "Scan the QR code with your authenticator app",
                    "step2": "Enter the 6-digit code to verify setup",
                    "step3": "Save your backup codes in a secure location"
                }
            }

        except Exception as e:
            logger.error(f"MFA setup error: {e}")
            await audit_service.log_security_event(
                "MFA_SETUP_FAILED",
                user_id=user_id,
                user_email=user_email,
                ip_address=ip_address,
                details={"error": str(e)}
            )
            raise

    async def verify_mfa_setup(self, user_id: str, user_email: str, secret: str,
                              verification_code: str, ip_address: Optional[str] = None) -> bool:
        """Verify MFA setup during initial configuration"""
        try:
            is_valid = self.verify_totp(secret, verification_code, user_id, user_email, ip_address)

            if is_valid:
                # Log successful MFA setup
                await audit_service.log_user_management_event(
                    "MFA_SETUP_COMPLETED",
                    target_user_id=user_id,
                    target_user_email=user_email,
                    performed_by_user_id=user_id,
                    performed_by_email=user_email,
                    ip_address=ip_address,
                    changes={"mfa_method": "totp", "status": "active"}
                )

                # Store secret securely in database (placeholder)
                await self._store_user_mfa_secret(user_id, secret)

            return is_valid

        except Exception as e:
            logger.error(f"MFA setup verification error: {e}")
            return False

    async def disable_mfa_for_user(self, user_id: str, user_email: str,
                                  performed_by_user_id: str, performed_by_email: str,
                                  ip_address: Optional[str] = None) -> bool:
        """Disable MFA for a user"""
        try:
            # Remove MFA secret from database (placeholder)
            await self._remove_user_mfa_secret(user_id)

            # Remove backup codes from cache
            if user_id in self.backup_codes_cache:
                del self.backup_codes_cache[user_id]

            # Log MFA disable
            await audit_service.log_user_management_event(
                "MFA_DISABLED",
                target_user_id=user_id,
                target_user_email=user_email,
                performed_by_user_id=performed_by_user_id,
                performed_by_email=performed_by_email,
                ip_address=ip_address,
                changes={"mfa_method": "totp", "status": "disabled"}
            )

            return True

        except Exception as e:
            logger.error(f"MFA disable error: {e}")
            await audit_service.log_security_event(
                "MFA_DISABLE_FAILED",
                user_id=performed_by_user_id,
                user_email=performed_by_email,
                ip_address=ip_address,
                details={"error": str(e), "target_user": user_id}
            )
            return False

    async def _store_user_mfa_secret(self, user_id: str, secret: str):
        """Store MFA secret securely (placeholder for database operation)"""
        # In production, encrypt the secret before storing
        import sqlite3
        conn = sqlite3.connect("test_bouncer.db")
        cursor = conn.cursor()

        # Create mfa_secrets table if it doesn't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mfa_secrets (
                user_id TEXT PRIMARY KEY,
                secret_hash TEXT NOT NULL,
                method TEXT DEFAULT 'totp',
                enabled BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Store hashed secret
        import hashlib
        secret_hash = hashlib.sha256(secret.encode()).hexdigest()

        cursor.execute("""
            INSERT OR REPLACE INTO mfa_secrets (user_id, secret_hash, enabled, updated_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        """, (user_id, secret_hash, True))

        conn.commit()
        conn.close()

    async def _remove_user_mfa_secret(self, user_id: str):
        """Remove MFA secret (placeholder for database operation)"""
        import sqlite3
        conn = sqlite3.connect("test_bouncer.db")
        cursor = conn.cursor()

        cursor.execute("UPDATE mfa_secrets SET enabled = FALSE WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()

    async def get_user_mfa_status(self, user_id: str) -> Dict[str, Any]:
        """Get MFA status for user"""
        try:
            import sqlite3
            conn = sqlite3.connect("test_bouncer.db")
            cursor = conn.cursor()

            cursor.execute("""
                SELECT enabled, method, created_at FROM mfa_secrets WHERE user_id = ?
            """, (user_id,))

            result = cursor.fetchone()
            conn.close()

            if result:
                return {
                    "mfa_enabled": result[0],
                    "mfa_method": result[1],
                    "mfa_setup_date": result[2],
                    "backup_codes_available": user_id in self.backup_codes_cache
                }
            else:
                return {
                    "mfa_enabled": False,
                    "mfa_method": None,
                    "mfa_setup_date": None,
                    "backup_codes_available": False
                }

        except Exception as e:
            logger.error(f"Get MFA status error: {e}")
            return {
                "mfa_enabled": False,
                "mfa_method": None,
                "mfa_setup_date": None,
                "backup_codes_available": False
            }

# Global MFA service instance
mfa_service = MFAService()