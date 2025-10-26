"""
Enterprise audit service for comprehensive logging and monitoring
"""
import json
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from enum import Enum
import asyncio
from pathlib import Path

class AuditEventType(Enum):
    """Audit event categories"""
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    USER_MANAGEMENT = "user_management"
    DATA_ACCESS = "data_access"
    CONFIGURATION = "configuration"
    SECURITY = "security"
    SYSTEM = "system"
    BUSINESS = "business"

class AuditEvent:
    """Structured audit event"""

    def __init__(
        self,
        event_type: AuditEventType,
        action: str,
        user_id: Optional[str] = None,
        user_email: Optional[str] = None,
        user_role: Optional[str] = None,
        ip_address: Optional[str] = None,
        resource: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        severity: str = "INFO"
    ):
        self.timestamp = datetime.now(timezone.utc)
        self.event_type = event_type.value
        self.action = action
        self.user_id = user_id
        self.user_email = user_email
        self.user_role = user_role
        self.ip_address = ip_address
        self.resource = resource
        self.details = details or {}
        self.severity = severity
        self.session_id = None
        self.request_id = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary for logging"""
        return {
            "timestamp": self.timestamp.isoformat(),
            "event_type": self.event_type,
            "action": self.action,
            "user_id": self.user_id,
            "user_email": self.user_email,
            "user_role": self.user_role,
            "ip_address": self.ip_address,
            "resource": self.resource,
            "details": self.details,
            "severity": self.severity,
            "session_id": self.session_id,
            "request_id": self.request_id
        }

class AuditService:
    """Enterprise audit service with structured logging"""

    def __init__(self, log_file: str = "logs/audit.log"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

        # Configure audit logger
        self.logger = logging.getLogger("audit")
        self.logger.setLevel(logging.INFO)

        # File handler
        file_handler = logging.FileHandler(self.log_file)
        file_handler.setLevel(logging.INFO)

        # Formatter
        formatter = logging.Formatter('%(message)s')
        file_handler.setFormatter(formatter)

        # Add handler if not already present
        if not self.logger.handlers:
            self.logger.addHandler(file_handler)

        # Security event logger
        self.security_logger = logging.getLogger("security_events")
        security_handler = logging.FileHandler("logs/security.log")
        security_handler.setFormatter(formatter)
        self.security_logger.addHandler(security_handler)
        self.security_logger.setLevel(logging.WARNING)

    async def log_event(self, event: AuditEvent) -> None:
        """Log an audit event"""
        try:
            # Log to audit file
            self.logger.info(json.dumps(event.to_dict()))

            # Log security events to security log
            if event.event_type in [AuditEventType.SECURITY.value, AuditEventType.AUTHENTICATION.value]:
                if event.severity in ["HIGH", "CRITICAL"]:
                    self.security_logger.warning(json.dumps(event.to_dict()))

        except Exception as e:
            # Fallback logging if audit logging fails
            error_logger = logging.getLogger("audit_error")
            error_logger.error(f"Audit logging failed: {e}")

    async def log_authentication_event(
        self,
        action: str,
        success: bool,
        user_id: Optional[str] = None,
        user_email: Optional[str] = None,
        user_role: Optional[str] = None,
        ip_address: Optional[str] = None,
        failure_reason: Optional[str] = None
    ) -> None:
        """Log authentication events"""
        severity = "CRITICAL" if not success and action == "LOGIN_FAILED" else "INFO"

        details = {"success": success}
        if failure_reason:
            details["failure_reason"] = failure_reason

        event = AuditEvent(
            event_type=AuditEventType.AUTHENTICATION,
            action=action,
            user_id=user_id,
            user_email=user_email,
            user_role=user_role,
            ip_address=ip_address,
            details=details,
            severity=severity
        )

        await self.log_event(event)

    async def log_authorization_event(
        self,
        action: str,
        resource: str,
        user_id: Optional[str] = None,
        user_email: Optional[str] = None,
        user_role: Optional[str] = None,
        ip_address: Optional[str] = None,
        granted: bool = True,
        required_permission: Optional[str] = None
    ) -> None:
        """Log authorization events"""
        severity = "HIGH" if not granted else "INFO"

        details = {
            "granted": granted,
            "resource": resource
        }
        if required_permission:
            details["required_permission"] = required_permission

        event = AuditEvent(
            event_type=AuditEventType.AUTHORIZATION,
            action=action,
            user_id=user_id,
            user_email=user_email,
            user_role=user_role,
            ip_address=ip_address,
            resource=resource,
            details=details,
            severity=severity
        )

        await self.log_event(event)

    async def log_user_management_event(
        self,
        action: str,
        target_user_id: Optional[str] = None,
        target_user_email: Optional[str] = None,
        performed_by_user_id: Optional[str] = None,
        performed_by_email: Optional[str] = None,
        performed_by_role: Optional[str] = None,
        ip_address: Optional[str] = None,
        changes: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log user management events"""
        details = {}
        if target_user_id:
            details["target_user_id"] = target_user_id
        if target_user_email:
            details["target_user_email"] = target_user_email
        if changes:
            details["changes"] = changes

        event = AuditEvent(
            event_type=AuditEventType.USER_MANAGEMENT,
            action=action,
            user_id=performed_by_user_id,
            user_email=performed_by_email,
            user_role=performed_by_role,
            ip_address=ip_address,
            details=details,
            severity="HIGH"
        )

        await self.log_event(event)

    async def log_data_access_event(
        self,
        action: str,
        resource: str,
        user_id: Optional[str] = None,
        user_email: Optional[str] = None,
        user_role: Optional[str] = None,
        ip_address: Optional[str] = None,
        record_count: Optional[int] = None,
        query_params: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log data access events"""
        details = {"resource": resource}
        if record_count is not None:
            details["record_count"] = record_count
        if query_params:
            details["query_params"] = query_params

        event = AuditEvent(
            event_type=AuditEventType.DATA_ACCESS,
            action=action,
            user_id=user_id,
            user_email=user_email,
            user_role=user_role,
            ip_address=ip_address,
            resource=resource,
            details=details,
            severity="INFO"
        )

        await self.log_event(event)

    async def log_security_event(
        self,
        action: str,
        severity: str = "HIGH",
        user_id: Optional[str] = None,
        user_email: Optional[str] = None,
        ip_address: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log security events"""
        event = AuditEvent(
            event_type=AuditEventType.SECURITY,
            action=action,
            user_id=user_id,
            user_email=user_email,
            ip_address=ip_address,
            details=details,
            severity=severity
        )

        await self.log_event(event)

    async def log_configuration_change(
        self,
        action: str,
        configuration_item: str,
        old_value: Any,
        new_value: Any,
        user_id: Optional[str] = None,
        user_email: Optional[str] = None,
        ip_address: Optional[str] = None
    ) -> None:
        """Log configuration changes"""
        details = {
            "configuration_item": configuration_item,
            "old_value": str(old_value),
            "new_value": str(new_value)
        }

        event = AuditEvent(
            event_type=AuditEventType.CONFIGURATION,
            action=action,
            user_id=user_id,
            user_email=user_email,
            ip_address=ip_address,
            details=details,
            severity="HIGH"
        )

        await self.log_event(event)

    async def search_audit_logs(
        self,
        event_type: Optional[str] = None,
        user_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Search audit logs (for admin dashboard)"""
        results = []

        try:
            with open(self.log_file, 'r') as f:
                for line in f:
                    try:
                        event_data = json.loads(line.strip())

                        # Apply filters
                        if event_type and event_data.get('event_type') != event_type:
                            continue

                        if user_id and event_data.get('user_id') != user_id:
                            continue

                        event_time = datetime.fromisoformat(event_data['timestamp'].replace('Z', '+00:00'))
                        if start_time and event_time < start_time:
                            continue

                        if end_time and event_time > end_time:
                            continue

                        results.append(event_data)

                        if len(results) >= limit:
                            break

                    except json.JSONDecodeError:
                        continue

        except FileNotFoundError:
            pass

        return results

    async def get_security_summary(
        self,
        hours: int = 24
    ) -> Dict[str, Any]:
        """Get security events summary for monitoring"""
        summary = {
            "total_events": 0,
            "failed_logins": 0,
            "authorization_failures": 0,
            "suspicious_activities": 0,
            "unique_ips": set(),
            "events_by_type": {},
            "events_by_hour": {}
        }

        start_time = datetime.now(timezone.utc).timestamp() - (hours * 3600)

        try:
            with open("logs/security.log", 'r') as f:
                for line in f:
                    try:
                        event_data = json.loads(line.strip())
                        event_time = datetime.fromisoformat(event_data['timestamp'].replace('Z', '+00:00')).timestamp()

                        if event_time < start_time:
                            continue

                        summary["total_events"] += 1

                        if event_data.get('ip_address'):
                            summary["unique_ips"].add(event_data['ip_address'])

                        event_type = event_data.get('event_type', 'unknown')
                        summary["events_by_type"][event_type] = summary["events_by_type"].get(event_type, 0) + 1

                        action = event_data.get('action', '')
                        if 'LOGIN_FAILED' in action:
                            summary["failed_logins"] += 1
                        elif 'AUTHORIZATION_DENIED' in action:
                            summary["authorization_failures"] += 1
                        elif action in ['RATE_LIMIT_EXCEEDED', 'SUSPICIOUS_ACTIVITY', 'INVALID_TOKEN_ATTEMPT']:
                            summary["suspicious_activities"] += 1

                        # Hourly breakdown
                        hour_key = datetime.fromtimestamp(event_time).strftime('%Y-%m-%d %H:00')
                        summary["events_by_hour"][hour_key] = summary["events_by_hour"].get(hour_key, 0) + 1

                    except json.JSONDecodeError:
                        continue

        except FileNotFoundError:
            pass

        # Convert set to count for JSON serialization
        summary["unique_ips"] = len(summary["unique_ips"])

        return summary

# Global audit service instance
audit_service = AuditService()