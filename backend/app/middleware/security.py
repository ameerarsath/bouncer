"""
Enterprise security middleware for rate limiting, audit logging, and session management
"""
import time
import logging
import hashlib
import json
from datetime import datetime, timezone
from typing import Dict, Optional, Tuple, Any
from collections import defaultdict
from fastapi import Request, HTTPException, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import jwt
from ..core.config import settings

# Configure security logging
security_logger = logging.getLogger("security")
security_handler = logging.FileHandler(settings.audit_log_file)
security_formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
security_handler.setFormatter(security_formatter)
security_logger.addHandler(security_handler)
security_logger.setLevel(logging.INFO)

# Rate limiting storage (in production, use Redis)
rate_limit_store: Dict[str, Dict[str, Any]] = defaultdict(dict)
session_store: Dict[str, Dict[str, Any]] = {}

# JWT settings
security = HTTPBearer()
JWT_ALGORITHM = settings.algorithm
SECRET_KEY = settings.secret_key

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Enterprise-grade rate limiting middleware"""

    def __init__(self, app, calls: int = settings.rate_limit_attempts, period: int = settings.rate_limit_window_minutes * 60):
        super().__init__(app)
        self.calls = calls
        self.period = period

    async def dispatch(self, request: Request, call_next):
        client_ip = self._get_client_ip(request)
        endpoint = f"{request.method}:{request.url.path}"

        # Check rate limit
        if not self._is_allowed(client_ip, endpoint):
            await self._log_security_event(
                "RATE_LIMIT_EXCEEDED",
                client_ip,
                endpoint,
                {"limit": self.calls, "period": self.period}
            )
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Please try again later."}
            )

        # Process request
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time

        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-Process-Time"] = str(process_time)

        return response

    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP with proxy support"""
        # Check for forwarded headers
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        return request.client.host if request.client else "unknown"

    def _is_allowed(self, client_ip: str, endpoint: str) -> bool:
        """Check if request is allowed based on rate limiting"""
        now = time.time()
        key = f"{client_ip}:{endpoint}"

        # Clean old entries
        if key in rate_limit_store:
            rate_limit_store[key]["requests"] = [
                req_time for req_time in rate_limit_store[key]["requests"]
                if now - req_time < self.period
            ]
        else:
            rate_limit_store[key] = {"requests": []}

        # Check if under limit
        if len(rate_limit_store[key]["requests"]) >= self.calls:
            return False

        # Add current request
        rate_limit_store[key]["requests"].append(now)
        return True

    async def _log_security_event(self, event_type: str, client_ip: str, endpoint: str, details: Dict):
        """Log security events"""
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "client_ip": client_ip,
            "endpoint": endpoint,
            "details": details
        }
        security_logger.warning(json.dumps(event))

class AuditLoggingMiddleware(BaseHTTPMiddleware):
    """Comprehensive audit logging middleware"""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        # Log request
        request_data = await self._capture_request_data(request)

        # Process request
        try:
            response = await call_next(request)
            status_code = response.status_code

            # Log successful request
            await self._log_audit_event(
                "REQUEST_COMPLETED",
                request_data,
                {"status_code": status_code, "duration": time.time() - start_time}
            )

            return response

        except Exception as e:
            # Log error
            await self._log_audit_event(
                "REQUEST_FAILED",
                request_data,
                {"error": str(e), "duration": time.time() - start_time}
            )
            raise

    async def _capture_request_data(self, request: Request) -> Dict:
        """Capture relevant request data for auditing"""
        data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "method": request.method,
            "url": str(request.url),
            "client_ip": request.headers.get("X-Forwarded-For", request.client.host if request.client else "unknown"),
            "user_agent": request.headers.get("User-Agent", "unknown"),
            "content_type": request.headers.get("Content-Type", "unknown"),
        }

        # Add user info if authenticated
        authorization = request.headers.get("Authorization")
        if authorization and authorization.startswith("Bearer "):
            try:
                token = authorization.split(" ")[1]
                payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
                data["user_id"] = payload.get("sub")
                data["user_email"] = payload.get("email")
                data["user_role"] = payload.get("role")
            except jwt.PyJWTError:
                data["auth_error"] = "Invalid token"

        return data

    async def _log_audit_event(self, event_type: str, request_data: Dict, response_data: Dict):
        """Log audit events"""
        event = {
            "event_type": event_type,
            "request": request_data,
            "response": response_data
        }
        security_logger.info(json.dumps(event))

class SessionManagementMiddleware(BaseHTTPMiddleware):
    """Enhanced session management with security features"""

    async def dispatch(self, request: Request, call_next):
        # Handle session validation for protected routes
        if self._is_protected_route(request.url.path):
            session_valid = await self._validate_session(request)
            if not session_valid:
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Session expired or invalid"}
                )

        response = await call_next(request)

        # Set secure session headers
        if request.url.path.startswith("/api/auth/login"):
            response.set_cookie(
                key="session_id",
                value=self._generate_session_id(),
                max_age=settings.access_token_expire_minutes * 60,
                httponly=True,
                secure=True,
                samesite="strict"
            )

        return response

    def _is_protected_route(self, path: str) -> bool:
        """Check if route requires session validation"""
        protected_patterns = [
            "/api/admin/",
            "/api/bookings/",
            "/api/users/profile"
        ]
        return any(pattern in path for pattern in protected_patterns)

    async def _validate_session(self, request: Request) -> bool:
        """Validate session token"""
        session_id = request.cookies.get("session_id")
        if not session_id:
            return False

        # In production, validate against Redis/database
        session_data = session_store.get(session_id)
        if not session_data:
            return False

        # Check session expiration
        if time.time() > session_data.get("expires_at", 0):
            del session_store[session_id]
            return False

        return True

    def _generate_session_id(self) -> str:
        """Generate secure session ID"""
        timestamp = str(time.time()).encode()
        random_data = b"secure_random_session_data"
        return hashlib.sha256(timestamp + random_data).hexdigest()

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add comprehensive security headers"""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)

        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

        return response

def verify_token(credentials: HTTPAuthorizationCredentials = security) -> Dict[str, Any]:
    """Enhanced JWT token verification with security checks"""
    token = credentials.credentials

    try:
        # Decode token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])

        # Security checks
        if payload.get("exp", 0) < time.time():
            raise HTTPException(status_code=401, detail="Token expired")

        if payload.get("iss") != "SecureGuard Enterprise":
            raise HTTPException(status_code=401, detail="Invalid token issuer")

        # Log token usage
        security_logger.info(f"Token validated for user {payload.get('sub')}")

        return payload

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError as e:
        await _log_security_event(
            "INVALID_TOKEN_ATTEMPT",
            "unknown",
            "token_validation",
            {"error": str(e)}
        )
        raise HTTPException(status_code=401, detail="Invalid token")

async def _log_security_event(event_type: str, client_ip: str, endpoint: str, details: Dict):
    """Log security events (helper function)"""
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "client_ip": client_ip,
        "endpoint": endpoint,
        "details": details
    }
    security_logger.warning(json.dumps(event))

class IPWhitelistMiddleware(BaseHTTPMiddleware):
    """IP whitelist middleware for admin endpoints"""

    def __init__(self, app, whitelist: Optional[list] = None):
        super().__init__(app)
        self.whitelist = whitelist or ["127.0.0.1", "::1"]

    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith("/api/admin/"):
            client_ip = request.headers.get("X-Forwarded-For", request.client.host if request.client else "unknown")
            if client_ip not in self.whitelist:
                await _log_security_event(
                    "UNAUTHORIZED_ADMIN_ACCESS",
                    client_ip,
                    str(request.url.path),
                    {"whitelist": self.whitelist}
                )
                return JSONResponse(
                    status_code=403,
                    content={"detail": "Access denied from this IP address"}
                )

        return await call_next(request)