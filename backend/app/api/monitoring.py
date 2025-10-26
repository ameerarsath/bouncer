"""
Enterprise monitoring and metrics API endpoints
"""
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.security import HTTPBearer
from typing import Dict, Any, Optional
from datetime import datetime, timezone, timedelta
from ..middleware.security import verify_token
from ..core.logging import enterprise_logger
from ..services.redis_service import redis_service
from ..core.database import DatabaseManager
from ..services.audit_service import audit_service
import psutil
import asyncio

router = APIRouter(prefix="/api/monitoring", tags=["monitoring"])
security = HTTPBearer()

@router.get("/system/health")
async def system_health_check():
    """Comprehensive system health check"""
    try:
        # Database health
        db_health = await DatabaseManager.check_connection()

        # Redis health
        redis_health = await redis_service.is_connected()

        # System resources
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        # Overall system health
        system_healthy = db_health and redis_health and cpu_percent < 90 and memory.percent < 90

        return {
            "status": "healthy" if system_healthy else "unhealthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "components": {
                "database": {
                    "status": "healthy" if db_health else "unhealthy",
                    "connection": "active" if db_health else "failed"
                },
                "redis": {
                    "status": "healthy" if redis_health else "unhealthy",
                    "connection": "active" if redis_health else "failed"
                },
                "system": {
                    "status": "healthy" if cpu_percent < 90 and memory.percent < 90 else "degraded",
                    "cpu_percent": cpu_percent,
                    "memory_percent": memory.percent,
                    "disk_percent": disk.percent
                }
            }
        }

    except Exception as e:
        enterprise_logger.get_logger("monitoring").error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

@router.get("/system/metrics")
async def system_metrics(current_user: dict = Depends(verify_token)):
    """Get detailed system metrics"""
    try:
        # System metrics
        cpu_info = psutil.cpu_times()._asdict()
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        # Network metrics
        network = psutil.net_io_counters()

        # Process metrics
        process = psutil.Process()
        process_memory = process.memory_info()
        process_cpu = process.cpu_percent()

        # Database metrics
        db_info = await DatabaseManager.get_database_info() if await DatabaseManager.check_connection() else {"error": "Database not connected"}

        # Redis metrics
        redis_stats = await redis_service.get_stats() if await redis_service.is_connected() else {"error": "Redis not connected"}

        # Application metrics
        app_metrics = {
            "uptime": "uptime_seconds",  # Would be calculated from app start time
            "version": "1.0.0",
            "environment": "production"
        }

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "system": {
                "cpu": {
                    "percent": psutil.cpu_percent(interval=1),
                    "times": cpu_info,
                    "count": psutil.cpu_count()
                },
                "memory": {
                    "total": memory.total,
                    "available": memory.available,
                    "used": memory.used,
                    "percent": memory.percent
                },
                "disk": {
                    "total": disk.total,
                    "used": disk.used,
                    "free": disk.free,
                    "percent": (disk.used / disk.total) * 100
                },
                "network": {
                    "bytes_sent": network.bytes_sent,
                    "bytes_recv": network.bytes_recv,
                    "packets_sent": network.packets_sent,
                    "packets_recv": network.packets_recv
                }
            },
            "process": {
                "pid": process.pid,
                "cpu_percent": process_cpu,
                "memory": {
                    "rss": process_memory.rss,
                    "vms": process_memory.vms,
                    "percent": process.memory_percent()
                },
                "threads": process.num_threads(),
                "status": process.status()
            },
            "database": db_info,
            "redis": redis_stats,
            "application": app_metrics
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")

@router.get("/logs/stats")
async def get_logging_stats(current_user: dict = Depends(verify_token)):
    """Get logging statistics"""
    try:
        log_stats = enterprise_logger.get_log_stats()

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "log_statistics": log_stats
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get log stats: {str(e)}")

@router.post("/logs/cleanup")
async def cleanup_logs(
    days: int = 30,
    current_user: dict = Depends(verify_token)
):
    """Clean up old log files"""
    try:
        # Verify admin permissions
        if current_user.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Admin access required")

        deleted_count = enterprise_logger.cleanup_old_logs(days)

        return {
            "message": f"Cleaned up {deleted_count} old log files",
            "days": days,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to cleanup logs: {str(e)}")

@router.get("/security/events")
async def get_security_events(
    hours: int = 24,
    current_user: dict = Depends(verify_token)
):
    """Get security events summary"""
    try:
        # Verify admin permissions
        if current_user.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Admin access required")

        security_summary = await audit_service.get_security_summary(hours)

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "period_hours": hours,
            "security_summary": security_summary
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get security events: {str(e)}")

@router.get("/performance/metrics")
async def get_performance_metrics(
    hours: int = 1,
    current_user: dict = Depends(verify_token)
):
    """Get performance metrics"""
    try:
        # Get performance logs from the last N hours
        since_time = datetime.now(timezone.utc) - timedelta(hours=hours)

        # This would typically query a metrics database or log aggregation system
        # For now, return real-time metrics
        performance_metrics = {
            "request_count": 0,  # Would be calculated from logs
            "avg_response_time": 0.0,  # Would be calculated from logs
            "error_rate": 0.0,  # Would be calculated from logs
            "throughput": 0.0,  # Would be calculated from logs
            "slow_queries": [],  # Would be identified from database logs
            "memory_usage": psutil.virtual_memory().percent,
            "cpu_usage": psutil.cpu_percent(interval=1),
            "disk_io": psutil.disk_io_counters()._asdict() if psutil.disk_io_counters() else {}
        }

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "period_hours": hours,
            "metrics": performance_metrics
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get performance metrics: {str(e)}")

@router.get("/cache/stats")
async def get_cache_statistics(current_user: dict = Depends(verify_token)):
    """Get cache statistics"""
    try:
        cache_stats = {}

        if await redis_service.is_connected():
            cache_stats = {
                "redis": await redis_service.get_stats(),
                "status": "connected"
            }
        else:
            cache_stats = {
                "redis": {"error": "Redis not connected"},
                "status": "disconnected"
            }

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "cache_statistics": cache_stats
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get cache stats: {str(e)}")

@router.post("/cache/clear")
async def clear_cache(
    pattern: Optional[str] = None,
    current_user: dict = Depends(verify_token)
):
    """Clear cache entries"""
    try:
        # Verify admin permissions for cache clearing
        if current_user.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Admin access required")

        cleared_count = await redis_service.clear_cache(pattern)

        return {
            "message": f"Cleared {cleared_count} cache entries",
            "pattern": pattern,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear cache: {str(e)}")

@router.get("/database/info")
async def get_database_info(current_user: dict = Depends(verify_token)):
    """Get database information"""
    try:
        if not await DatabaseManager.check_connection():
            raise HTTPException(status_code=503, detail="Database not connected")

        db_info = await DatabaseManager.get_database_info()

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "database_info": db_info
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get database info: {str(e)}")

@router.get("/application/status")
async def get_application_status():
    """Get application status and configuration"""
    try:
        from ..core.config import settings

        status = {
            "application": {
                "name": settings.app_name,
                "version": settings.app_version,
                "environment": "production" if not settings.debug else "development",
                "uptime": "uptime_seconds"  # Would calculate from start time
            },
            "features": {
                "mfa_enabled": settings.enable_mfa,
                "audit_logging": settings.enable_audit_logging,
                "rate_limiting": True,
                "health_checks": settings.enable_health_checks
            },
            "configuration": {
                "log_level": settings.log_level,
                "max_concurrent_sessions": settings.max_concurrent_sessions,
                "token_expiry_minutes": settings.access_token_expire_minutes,
                "password_policy": {
                    "min_length": settings.password_min_length,
                    "require_uppercase": settings.password_require_uppercase,
                    "require_lowercase": settings.password_require_lowercase,
                    "require_numbers": settings.password_require_numbers,
                    "require_symbols": settings.password_require_symbols
                }
            }
        }

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": status
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get application status: {str(e)}")

@router.get("/alerts")
async def get_system_alerts(current_user: dict = Depends(verify_token)):
    """Get system alerts and warnings"""
    try:
        alerts = []

        # Check system resources
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        # Resource alerts
        if cpu_percent > 80:
            alerts.append({
                "type": "warning",
                "category": "resource",
                "message": f"High CPU usage: {cpu_percent:.1f}%",
                "severity": "high" if cpu_percent > 90 else "medium"
            })

        if memory.percent > 80:
            alerts.append({
                "type": "warning",
                "category": "resource",
                "message": f"High memory usage: {memory.percent:.1f}%",
                "severity": "high" if memory.percent > 90 else "medium"
            })

        if disk.percent > 80:
            alerts.append({
                "type": "warning",
                "category": "resource",
                "message": f"High disk usage: {disk.percent:.1f}%",
                "severity": "high" if disk.percent > 90 else "medium"
            })

        # Service availability alerts
        if not await DatabaseManager.check_connection():
            alerts.append({
                "type": "critical",
                "category": "service",
                "message": "Database connection lost",
                "severity": "critical"
            })

        if not await redis_service.is_connected():
            alerts.append({
                "type": "warning",
                "category": "service",
                "message": "Redis connection lost",
                "severity": "high"
            })

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "alerts": alerts,
            "alert_count": len(alerts)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get alerts: {str(e)}")