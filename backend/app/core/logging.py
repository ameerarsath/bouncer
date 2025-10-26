"""
Enterprise structured logging configuration and management
"""
import logging
import logging.handlers
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional
from pythonjsonlogger import jsonlogger
from .config import settings

class StructuredFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter for structured logging"""

    def add_fields(self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]):
        """Add custom fields to log records"""
        super().add_fields(log_record, record, message_dict)

        # Add timestamp
        if not log_record.get('timestamp'):
            log_record['timestamp'] = datetime.now(timezone.utc).isoformat()

        # Add log level
        if log_record.get('level'):
            log_record['level'] = log_record['level'].upper()
        else:
            log_record['level'] = record.levelname

        # Add application info
        log_record['application'] = settings.app_name
        log_record['version'] = settings.app_version
        log_record['environment'] = 'production' if not settings.debug else 'development'

        # Add module and function info
        if not log_record.get('module'):
            log_record['module'] = record.module

        if not log_record.get('function'):
            log_record['function'] = record.funcName

        # Add line number
        if not log_record.get('line_number'):
            log_record['line_number'] = record.lineno

        # Remove default fields that are redundant
        log_record.pop('levelno', None)
        log_record.pop('msecs', None)
        log_record.pop('relativeCreated', None)
        log_record.pop('thread', None)
        log_record.pop('threadName', None)
        log_record.pop('processName', None)

class ContextFilter(logging.Filter):
    """Filter to add request context to log records"""

    def filter(self, record: logging.LogRecord) -> bool:
        """Add context information to log records"""
        # Add request ID if available
        if hasattr(record, 'request_id'):
            record.request_id = getattr(record, 'request_id')

        # Add user ID if available
        if hasattr(record, 'user_id'):
            record.user_id = getattr(record, 'user_id')

        # Add session ID if available
        if hasattr(record, 'session_id'):
            record.session_id = getattr(record, 'session_id')

        # Add IP address if available
        if hasattr(record, 'ip_address'):
            record.ip_address = getattr(record, 'ip_address')

        return True

class EnterpriseLogger:
    """Enterprise logging manager"""

    def __init__(self):
        self.loggers = {}
        self.context_filter = ContextFilter()
        self.setup_logging()

    def setup_logging(self):
        """Setup structured logging configuration"""
        # Create logs directory
        logs_dir = Path(settings.log_file).parent
        logs_dir.mkdir(parents=True, exist_ok=True)

        # Root logger configuration
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, settings.log_level.upper()))

        # Clear existing handlers
        root_logger.handlers.clear()

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, settings.log_level.upper()))
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        console_handler.addFilter(self.context_filter)
        root_logger.addHandler(console_handler)

        # JSON file handler for structured logs
        json_file_handler = logging.handlers.RotatingFileHandler(
            filename=settings.log_file,
            maxBytes=50 * 1024 * 1024,  # 50MB
            backupCount=10,
            encoding='utf-8'
        )
        json_file_handler.setLevel(logging.INFO)
        json_formatter = StructuredFormatter(
            '%(timestamp)s %(level)s %(name)s %(module)s %(function)s %(message)s'
        )
        json_file_handler.setFormatter(json_formatter)
        json_file_handler.addFilter(self.context_filter)
        root_logger.addHandler(json_file_handler)

        # Error file handler
        error_log_file = logs_dir / "errors.log"
        error_handler = logging.handlers.RotatingFileHandler(
            filename=error_log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(json_formatter)
        error_handler.addFilter(self.context_filter)
        root_logger.addHandler(error_handler)

        # Security event handler
        security_log_file = logs_dir / "security.log"
        security_handler = logging.handlers.RotatingFileHandler(
            filename=security_log_file,
            maxBytes=20 * 1024 * 1024,  # 20MB
            backupCount=7,
            encoding='utf-8'
        )
        security_handler.setLevel(logging.WARNING)
        security_handler.setFormatter(json_formatter)
        security_handler.addFilter(self.context_filter)

        # Security logger
        security_logger = logging.getLogger('security')
        security_logger.addHandler(security_handler)
        security_logger.setLevel(logging.WARNING)
        security_logger.propagate = False

        # Audit logger
        audit_log_file = logs_dir / "audit.log"
        audit_handler = logging.handlers.RotatingFileHandler(
            filename=audit_log_file,
            maxBytes=100 * 1024 * 1024,  # 100MB
            backupCount=30,
            encoding='utf-8'
        )
        audit_handler.setLevel(logging.INFO)
        audit_handler.setFormatter(json_formatter)
        audit_handler.addFilter(self.context_filter)

        audit_logger = logging.getLogger('audit')
        audit_logger.addHandler(audit_handler)
        audit_logger.setLevel(logging.INFO)
        audit_logger.propagate = False

        # Performance logger
        performance_log_file = logs_dir / "performance.log"
        performance_handler = logging.handlers.RotatingFileHandler(
            filename=performance_log_file,
            maxBytes=30 * 1024 * 1024,  # 30MB
            backupCount=10,
            encoding='utf-8'
        )
        performance_handler.setLevel(logging.INFO)
        performance_handler.setFormatter(json_formatter)
        performance_handler.addFilter(self.context_filter)

        performance_logger = logging.getLogger('performance')
        performance_logger.addHandler(performance_handler)
        performance_logger.setLevel(logging.INFO)
        performance_logger.propagate = False

    def get_logger(self, name: str) -> logging.Logger:
        """Get or create logger with enterprise configuration"""
        if name not in self.loggers:
            logger = logging.getLogger(name)
            logger.addFilter(self.context_filter)
            self.loggers[name] = logger
        return self.loggers[name]

    def log_structured_event(self, logger_name: str, level: str, event: Dict[str, Any], message: str = ""):
        """Log structured event with context"""
        logger = self.get_logger(logger_name)
        log_method = getattr(logger, level.lower(), logger.info)

        # Create extra dict for context
        extra = {}
        for key, value in event.items():
            if key not in ['message']:
                extra[key] = value

        log_method(message, extra=extra)

    def log_security_event(self, event_type: str, severity: str, details: Dict[str, Any],
                          user_id: Optional[str] = None, ip_address: Optional[str] = None):
        """Log security event"""
        event = {
            "event_type": event_type,
            "severity": severity,
            "category": "security",
            **details
        }

        if user_id:
            event["user_id"] = user_id

        if ip_address:
            event["ip_address"] = ip_address

        level = "critical" if severity == "CRITICAL" else "warning"
        self.log_structured_event("security", level, event, f"Security event: {event_type}")

    def log_performance_metric(self, metric_name: str, value: float, unit: str,
                              tags: Optional[Dict[str, str]] = None):
        """Log performance metric"""
        event = {
            "metric_name": metric_name,
            "value": value,
            "unit": unit,
            "category": "performance"
        }

        if tags:
            event["tags"] = tags

        self.log_structured_event("performance", "info", event, f"Performance metric: {metric_name}")

    def log_audit_event(self, action: str, resource: str, user_id: Optional[str] = None,
                       user_email: Optional[str] = None, ip_address: Optional[str] = None,
                       details: Optional[Dict[str, Any]] = None):
        """Log audit event"""
        event = {
            "action": action,
            "resource": resource,
            "category": "audit"
        }

        if user_id:
            event["user_id"] = user_id

        if user_email:
            event["user_email"] = user_email

        if ip_address:
            event["ip_address"] = ip_address

        if details:
            event.update(details)

        self.log_structured_event("audit", "info", event, f"Audit: {action} on {resource}")

    def log_error(self, error: Exception, context: Optional[Dict[str, Any]] = None,
                 user_id: Optional[str] = None, request_id: Optional[str] = None):
        """Log error with full context"""
        event = {
            "error_type": type(error).__name__,
            "error_message": str(error),
            "category": "error"
        }

        if context:
            event["context"] = context

        if user_id:
            event["user_id"] = user_id

        if request_id:
            event["request_id"] = request_id

        # Add traceback for errors
        import traceback
        event["traceback"] = traceback.format_exc()

        self.log_structured_event("error", "error", event, f"Error: {type(error).__name__}")

    def get_log_stats(self) -> Dict[str, Any]:
        """Get logging statistics"""
        try:
            logs_dir = Path(settings.log_file).parent
            stats = {}

            for log_file in logs_dir.glob("*.log*"):
                stat = log_file.stat()
                stats[log_file.name] = {
                    "size_bytes": stat.st_size,
                    "size_human": self._format_bytes(stat.st_size),
                    "last_modified": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat()
                }

            return stats

        except Exception as e:
            return {"error": str(e)}

    def _format_bytes(self, bytes_value: int) -> str:
        """Format bytes in human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.1f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.1f} TB"

    def cleanup_old_logs(self, days: int = 30):
        """Clean up old log files"""
        try:
            logs_dir = Path(settings.log_file).parent
            cutoff_time = datetime.now(timezone.utc).timestamp() - (days * 24 * 60 * 60)

            deleted_count = 0
            for log_file in logs_dir.glob("*.log*"):
                if log_file.stat().st_mtime < cutoff_time:
                    log_file.unlink()
                    deleted_count += 1

            self.get_logger("logging").info(f"Cleaned up {deleted_count} old log files")
            return deleted_count

        except Exception as e:
            self.get_logger("logging").error(f"Failed to cleanup old logs: {e}")
            return 0

# Global enterprise logger instance
enterprise_logger = EnterpriseLogger()

def get_logger(name: str) -> logging.Logger:
    """Get enterprise logger"""
    return enterprise_logger.get_logger(name)

# Utility functions for structured logging
def log_security_event(event_type: str, severity: str = "INFO", details: Optional[Dict[str, Any]] = None,
                      user_id: Optional[str] = None, ip_address: Optional[str] = None):
    """Log security event"""
    enterprise_logger.log_security_event(event_type, severity, details or {}, user_id, ip_address)

def log_performance_metric(metric_name: str, value: float, unit: str, tags: Optional[Dict[str, str]] = None):
    """Log performance metric"""
    enterprise_logger.log_performance_metric(metric_name, value, unit, tags)

def log_audit_event(action: str, resource: str, user_id: Optional[str] = None,
                   user_email: Optional[str] = None, ip_address: Optional[str] = None,
                   details: Optional[Dict[str, Any]] = None):
    """Log audit event"""
    enterprise_logger.log_audit_event(action, resource, user_id, user_email, ip_address, details)

def log_error(error: Exception, context: Optional[Dict[str, Any]] = None,
             user_id: Optional[str] = None, request_id: Optional[str] = None):
    """Log error with context"""
    enterprise_logger.log_error(error, context, user_id, request_id)

# Request context middleware support
class RequestLogger:
    """Request logging utility"""

    @staticmethod
    def log_request(request, response: Any = None, duration: Optional[float] = None):
        """Log HTTP request"""
        logger = get_logger("request")

        log_data = {
            "method": request.method,
            "url": str(request.url),
            "user_agent": request.headers.get("user-agent", "unknown"),
            "ip_address": request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
        }

        if response:
            log_data["status_code"] = response.status_code
            log_data["response_size"] = len(str(response.body)) if hasattr(response, 'body') else 0

        if duration:
            log_data["duration_ms"] = round(duration * 1000, 2)

        # Add user context if available
        if hasattr(request.state, 'user_id'):
            log_data["user_id"] = request.state.user_id

        if hasattr(request.state, 'session_id'):
            log_data["session_id"] = request.state.session_id

        level = "info" if not response or response.status_code < 400 else "warning"
        getattr(logger, level)(f"{request.method} {request.url.path}", extra=log_data)