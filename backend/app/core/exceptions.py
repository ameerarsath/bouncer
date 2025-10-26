"""
Enterprise exception handling and error management
"""
from typing import Dict, Any, Optional
from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
import logging
from datetime import datetime, timezone
from .logging import get_logger, log_error

logger = get_logger(__name__)

class BaseEnterpriseException(Exception):
    """Base exception for enterprise application"""

    def __init__(
        self,
        message: str,
        error_code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
        user_message: Optional[str] = None
    ):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or {}
        self.user_message = user_message or "An unexpected error occurred"
        self.timestamp = datetime.now(timezone.utc).isoformat()
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for API responses"""
        return {
            "error": {
                "code": self.error_code,
                "message": self.user_message,
                "timestamp": self.timestamp,
                "details": self.details
            }
        }

class ValidationException(BaseEnterpriseException):
    """Validation error exception"""

    def __init__(self, message: str, field: Optional[str] = None, value: Optional[Any] = None):
        details = {}
        if field:
            details["field"] = field
        if value:
            details["value"] = str(value)

        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            status_code=400,
            details=details,
            user_message="Invalid input provided"
        )

class AuthenticationException(BaseEnterpriseException):
    """Authentication error exception"""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code="AUTHENTICATION_ERROR",
            status_code=401,
            details=details or {},
            user_message="Authentication failed"
        )

class AuthorizationException(BaseEnterpriseException):
    """Authorization error exception"""

    def __init__(self, message: str, resource: Optional[str] = None, action: Optional[str] = None):
        details = {}
        if resource:
            details["resource"] = resource
        if action:
            details["action"] = action

        super().__init__(
            message=message,
            error_code="AUTHORIZATION_ERROR",
            status_code=403,
            details=details,
            user_message="You don't have permission to perform this action"
        )

class ResourceNotFoundException(BaseEnterpriseException):
    """Resource not found exception"""

    def __init__(self, resource_type: str, resource_id: Optional[str] = None):
        details = {"resource_type": resource_type}
        if resource_id:
            details["resource_id"] = resource_id

        super().__init__(
            message=f"{resource_type} not found",
            error_code="RESOURCE_NOT_FOUND",
            status_code=404,
            details=details,
            user_message="The requested resource was not found"
        )

class ConflictException(BaseEnterpriseException):
    """Conflict exception"""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code="CONFLICT_ERROR",
            status_code=409,
            details=details or {},
            user_message="The request conflicts with existing data"
        )

class RateLimitException(BaseEnterpriseException):
    """Rate limit exception"""

    def __init__(self, message: str = "Rate limit exceeded", retry_after: Optional[int] = None):
        details = {}
        if retry_after:
            details["retry_after"] = retry_after

        super().__init__(
            message=message,
            error_code="RATE_LIMIT_EXCEEDED",
            status_code=429,
            details=details,
            user_message="Too many requests. Please try again later"
        )

class ExternalServiceException(BaseEnterpriseException):
    """External service error exception"""

    def __init__(self, service_name: str, message: str, status_code: int = 502):
        details = {"service_name": service_name}

        super().__init__(
            message=f"External service error: {message}",
            error_code="EXTERNAL_SERVICE_ERROR",
            status_code=status_code,
            details=details,
            user_message="A required external service is unavailable"
        )

class DatabaseException(BaseEnterpriseException):
    """Database error exception"""

    def __init__(self, message: str, operation: Optional[str] = None):
        details = {}
        if operation:
            details["operation"] = operation

        super().__init__(
            message=f"Database error: {message}",
            error_code="DATABASE_ERROR",
            status_code=500,
            details=details,
            user_message="A database error occurred"
        )

class CacheException(BaseEnterpriseException):
    """Cache error exception"""

    def __init__(self, message: str, cache_type: str = "redis"):
        details = {"cache_type": cache_type}

        super().__init__(
            message=f"Cache error: {message}",
            error_code="CACHE_ERROR",
            status_code=500,
            details=details,
            user_message="A caching error occurred"
        )

class ConfigurationException(BaseEnterpriseException):
    """Configuration error exception"""

    def __init__(self, message: str, config_key: Optional[str] = None):
        details = {}
        if config_key:
            details["config_key"] = config_key

        super().__init__(
            message=f"Configuration error: {message}",
            error_code="CONFIGURATION_ERROR",
            status_code=500,
            details=details,
            user_message="System configuration error"
        )

class SecurityException(BaseEnterpriseException):
    """Security-related exception"""

    def __init__(self, message: str, severity: str = "HIGH", details: Optional[Dict[str, Any]] = None):
        exception_details = {"severity": severity}
        if details:
            exception_details.update(details)

        super().__init__(
            message=f"Security error: {message}",
            error_code="SECURITY_ERROR",
            status_code=500,
            details=exception_details,
            user_message="A security-related error occurred"
        )

class BusinessLogicException(BaseEnterpriseException):
    """Business logic violation exception"""

    def __init__(self, message: str, rule: Optional[str] = None, context: Optional[Dict[str, Any]] = None):
        details = {}
        if rule:
            details["rule"] = rule
        if context:
            details["context"] = context

        super().__init__(
            message=message,
            error_code="BUSINESS_LOGIC_ERROR",
            status_code=422,
            details=details,
            user_message="The request violates business rules"
        )

# Exception handler utilities
class ExceptionHandler:
    """Enterprise exception handler with logging and monitoring"""

    @staticmethod
    async def handle_exception(request: Request, exc: Exception) -> JSONResponse:
        """Handle exceptions and return appropriate response"""
        request_id = getattr(request.state, 'request_id', 'unknown')
        user_id = getattr(request.state, 'user_id', None)
        ip_address = request.headers.get('x-forwarded-for', request.client.host if request.client else 'unknown')

        # Convert to enterprise exception if needed
        if not isinstance(exc, BaseEnterpriseException):
            if isinstance(exc, HTTPException):
                exc = BaseEnterpriseException(
                    message=exc.detail,
                    error_code="HTTP_EXCEPTION",
                    status_code=exc.status_code,
                    user_message=exc.detail
                )
            else:
                exc = BaseEnterpriseException(
                    message=str(exc),
                    error_code="INTERNAL_SERVER_ERROR",
                    status_code=500,
                    user_message="An unexpected error occurred"
                )

        # Log the error with context
        log_error(
            exc,
            context={
                "request_id": request_id,
                "method": request.method,
                "url": str(request.url),
                "ip_address": ip_address,
                "user_agent": request.headers.get("user-agent", "unknown")
            },
            user_id=user_id,
            request_id=request_id
        )

        # Log security events for security exceptions
        if exc.error_code == "SECURITY_ERROR":
            from .logging import log_security_event
            log_security_event(
                event_type="SECURITY_EXCEPTION",
                severity=exc.details.get("severity", "MEDIUM"),
                details={
                    "error_code": exc.error_code,
                    "message": exc.message,
                    "request_id": request_id
                },
                user_id=user_id,
                ip_address=ip_address
            )

        # Return appropriate response
        response_content = exc.to_dict()
        response_content["request_id"] = request_id

        # Add retry header for rate limit exceptions
        headers = {}
        if exc.error_code == "RATE_LIMIT_EXCEEDED" and exc.details.get("retry_after"):
            headers["Retry-After"] = str(exc.details["retry_after"])

        # Add security headers for security exceptions
        if exc.error_code == "SECURITY_ERROR":
            headers["X-Content-Type-Options"] = "nosniff"
            headers["X-Frame-Options"] = "DENY"

        return JSONResponse(
            status_code=exc.status_code,
            content=response_content,
            headers=headers
        )

    @staticmethod
    def create_validation_error(field: str, message: str, value: Any = None) -> ValidationException:
        """Create validation error with consistent format"""
        return ValidationException(
            message=f"{field}: {message}",
            field=field,
            value=value
        )

    @staticmethod
    def create_auth_error(message: str, details: Optional[Dict[str, Any]] = None) -> AuthenticationException:
        """Create authentication error with consistent format"""
        return AuthenticationException(
            message=message,
            details=details
        )

    @staticmethod
    def create_authorization_error(resource: str, action: str) -> AuthorizationException:
        """Create authorization error with consistent format"""
        return AuthorizationException(
            message=f"Access denied to {action} on {resource}",
            resource=resource,
            action=action
        )

    @staticmethod
    def create_not_found_error(resource_type: str, resource_id: str = None) -> ResourceNotFoundException:
        """Create not found error with consistent format"""
        return ResourceNotFoundException(
            resource_type=resource_type,
            resource_id=resource_id
        )

    @staticmethod
    def create_rate_limit_error(retry_after: int = None) -> RateLimitException:
        """Create rate limit error with consistent format"""
        return RateLimitException(retry_after=retry_after)

    @staticmethod
    def create_external_service_error(service_name: str, error_message: str) -> ExternalServiceException:
        """Create external service error with consistent format"""
        return ExternalServiceException(
            service_name=service_name,
            message=error_message
        )

# Utility functions for common error patterns
def raise_validation_error(field: str, message: str, value: Any = None):
    """Raise validation error"""
    raise ExceptionHandler.create_validation_error(field, message, value)

def raise_auth_error(message: str, details: Optional[Dict[str, Any]] = None):
    """Raise authentication error"""
    raise ExceptionHandler.create_auth_error(message, details)

def raise_authorization_error(resource: str, action: str):
    """Raise authorization error"""
    raise ExceptionHandler.create_authorization_error(resource, action)

def raise_not_found_error(resource_type: str, resource_id: str = None):
    """Raise not found error"""
    raise ExceptionHandler.create_not_found_error(resource_type, resource_id)

def raise_rate_limit_error(retry_after: int = None):
    """Raise rate limit error"""
    raise ExceptionHandler.create_rate_limit_error(retry_after)

def raise_external_service_error(service_name: str, error_message: str):
    """Raise external service error"""
    raise ExceptionHandler.create_external_service_error(service_name, error_message)

# Decorator for error handling
def handle_exceptions(func):
    """Decorator to handle exceptions in async functions"""
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except BaseEnterpriseException:
            raise  # Re-raise enterprise exceptions as-is
        except Exception as e:
            logger.error(f"Unhandled exception in {func.__name__}: {e}", exc_info=True)
            raise BaseEnterpriseException(
                message=str(e),
                error_code="INTERNAL_ERROR",
                status_code=500
            )
    return wrapper