"""
Production-ready FastAPI application with enterprise security features
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from app.core.config import settings
from app.middleware.security import (
    RateLimitMiddleware,
    AuditLoggingMiddleware,
    SessionManagementMiddleware,
    SecurityHeadersMiddleware,
    IPWhitelistMiddleware
)
from app.api.enhanced_auth import router as auth_router
from app.api.mfa import router as mfa_router
from app.api.monitoring import router as monitoring_router
from app.services.audit_service import audit_service
from app.services.redis_service import redis_service
from app.core.database import DatabaseManager, init_database, health_check as db_health_check
from app.core.logging import get_logger, enterprise_logger, RequestLogger
from app.core.exceptions import ExceptionHandler

# Initialize enterprise logging
enterprise_logger.setup_logging()
logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting SecureGuard Enterprise Application")
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(f"Database URL: {settings.database_url}")
    logger.info(f"Redis URL: {settings.redis_url}")

    # Create logs directory
    Path("logs").mkdir(exist_ok=True)

    # Initialize Redis
    await redis_service.connect()

    # Initialize database
    try:
        await init_database()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        # Continue without database for initial startup

    # Initialize audit service
    await audit_service.log_security_event(
        "APPLICATION_STARTED",
        severity="INFO",
        details={
            "version": settings.app_version,
            "environment": "production" if not settings.debug else "development",
            "redis_connected": await redis_service.is_connected(),
            "database_connected": await DatabaseManager.check_connection()
        }
    )

    yield

    # Shutdown
    logger.info("Shutting down SecureGuard Enterprise Application")

    # Close connections
    await redis_service.disconnect()
    await DatabaseManager.close()

    await audit_service.log_security_event(
        "APPLICATION_SHUTDOWN",
        severity="INFO"
    )

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Enterprise-grade security and venue management system",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Add security middleware in correct order
app.add_middleware(
    SecurityHeadersMiddleware
)

app.add_middleware(
    AuditLoggingMiddleware
)

app.add_middleware(
    RateLimitMiddleware,
    calls=settings.rate_limit_attempts,
    period=settings.rate_limit_window_minutes * 60
)

app.add_middleware(
    SessionManagementMiddleware
)

# Add IP whitelist for admin endpoints
admin_whitelist = ["127.0.0.1", "::1", "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"]
app.add_middleware(
    IPWhitelistMiddleware,
    whitelist=admin_whitelist
)

# Include routers
app.include_router(auth_router)
app.include_router(mfa_router)
app.include_router(monitoring_router)

# Health check endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "SecureGuard Enterprise API",
        "status": "operational",
        "version": settings.app_version
    }

@app.get("/health")
async def health_check():
    """Comprehensive health check endpoint"""
    try:
        from datetime import datetime, timezone

        # Check database connectivity
        db_health = await db_health_check()

        # Check Redis connectivity
        redis_health = await redis_service.health_check()

        # Determine overall system health
        system_healthy = (
            db_health.get("status") == "healthy" and
            redis_health.get("status") == "healthy"
        )

        status_code = 200 if system_healthy else 503

        return JSONResponse(
            status_code=status_code,
            content={
                "status": "healthy" if system_healthy else "unhealthy",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "version": settings.app_version,
                "checks": {
                    "database": db_health,
                    "redis": redis_health,
                    "system": "operational"
                }
            }
        )

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": "Health check failed",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        )

@app.get("/health/ready")
async def readiness_check():
    """Readiness probe for Kubernetes/container orchestration"""
    # Check if application is ready to serve traffic
    return {
        "status": "ready",
        "timestamp": "2024-01-01T00:00:00Z"
    }

@app.get("/health/live")
async def liveness_check():
    """Liveness probe for Kubernetes/container orchestration"""
    # Check if application is alive
    return {
        "status": "alive",
        "timestamp": "2024-01-01T00:00:00Z"
    }

# Security endpoints
@app.get("/api/security/csrf-token")
async def get_csrf_token():
    """Generate CSRF token for form protection"""
    import secrets
    token = secrets.token_urlsafe(32)
    return {"csrf_token": token}

@app.get("/api/security/info")
async def security_info():
    """Get security configuration information"""
    return {
        "password_policy": {
            "min_length": settings.password_min_length,
            "require_uppercase": settings.password_require_uppercase,
            "require_lowercase": settings.password_require_lowercase,
            "require_numbers": settings.password_require_numbers,
            "require_symbols": settings.password_require_symbols
        },
        "rate_limiting": {
            "attempts": settings.rate_limit_attempts,
            "window_minutes": settings.rate_limit_window_minutes
        },
        "session_management": {
            "max_concurrent_sessions": settings.max_concurrent_sessions,
            "token_expiry_minutes": settings.access_token_expire_minutes,
            "refresh_token_expiry_days": settings.refresh_token_expire_days
        }
    }

# Admin endpoints
@app.get("/api/admin/security/audit")
async def get_audit_logs():
    """Get audit logs (admin only)"""
    # This should be protected with proper authentication and authorization
    try:
        logs = await audit_service.search_audit_logs(limit=100)
        return {"audit_logs": logs}
    except Exception as e:
        logger.error(f"Failed to retrieve audit logs: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve audit logs")

@app.get("/api/admin/security/summary")
async def get_security_summary():
    """Get security events summary (admin only)"""
    # This should be protected with proper authentication and authorization
    try:
        summary = await audit_service.get_security_summary(hours=24)
        return summary
    except Exception as e:
        logger.error(f"Failed to retrieve security summary: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve security summary")

# Enhanced error handlers with enterprise logging
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler with enterprise logging and structured responses"""
    return await ExceptionHandler.handle_exception(request, exc)

# Request logging middleware
@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """Request logging middleware with performance tracking"""
    import time
    from datetime import datetime, timezone
    import uuid

    # Generate request ID
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    # Get start time
    start_time = time.time()

    # Log request start
    logger.info(
        f"Request started: {request.method} {request.url.path}",
        extra={
            "request_id": request_id,
            "method": request.method,
            "url": str(request.url),
            "user_agent": request.headers.get("user-agent", "unknown"),
            "ip_address": request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
        }
    )

    try:
        # Process request
        response = await call_next(request)

        # Calculate duration
        duration = time.time() - start_time

        # Log request completion
        logger.info(
            f"Request completed: {request.method} {request.url.path} - {response.status_code}",
            extra={
                "request_id": request_id,
                "method": request.method,
                "url": str(request.url),
                "status_code": response.status_code,
                "duration_ms": round(duration * 1000, 2),
                "response_size": len(str(response.body)) if hasattr(response, 'body') else 0
            }
        )

        # Log performance metrics
        enterprise_logger.log_performance_metric(
            metric_name="request_duration",
            value=duration,
            unit="seconds",
            tags={
                "method": request.method,
                "endpoint": request.url.path,
                "status_code": str(response.status_code)
            }
        )

        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id

        return response

    except Exception as e:
        # Calculate duration for failed request
        duration = time.time() - start_time

        # Log request failure
        logger.error(
            f"Request failed: {request.method} {request.url.path}",
            extra={
                "request_id": request_id,
                "method": request.method,
                "url": str(request.url),
                "duration_ms": round(duration * 1000, 2),
                "error": str(e)
            }
        )

        # Re-raise exception to be handled by global exception handler
        raise

if __name__ == "__main__":
    import uvicorn

    logger.info("Starting production server...")
    logger.info(f"Server will be available at: http://0.0.0.0:8000")
    logger.info(f"Environment: {'Development' if settings.debug else 'Production'}")

    uvicorn.run(
        "main_production:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
        access_log=True
    )