"""
Enterprise metrics and monitoring endpoints

Provides:
- Prometheus-compatible metrics
- Health check endpoints (liveness/readiness)
- System metrics (CPU, memory, disk)
- Application metrics (requests, users, tokens)
"""

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Dict, List
import psutil
import time
import os

from src.api.database import (
    get_db,
    UserModel,
    ActivityLogModel,
    RefreshTokenModel,
    TokenBlacklistModel,
    check_database_health
)

# Create router for metrics endpoints
router = APIRouter(prefix="/metrics", tags=["metrics"])

# Store application start time
app_start_time = time.time()


# Health check endpoints
@router.get("/health", summary="Basic health check")
async def health_check():
    """
    Basic health check endpoint.
    
    Returns 200 if the application is running.
    Used for basic uptime monitoring.
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "uptime_seconds": time.time() - app_start_time
    }


@router.get("/health/live", summary="Liveness probe")
async def liveness_probe():
    """
    Kubernetes liveness probe.
    
    Returns 200 if the application process is alive.
    If this fails, Kubernetes will restart the pod.
    """
    return {"status": "alive"}


@router.get("/health/ready", summary="Readiness probe")
async def readiness_probe(db: Session = Depends(get_db)):
    """
    Kubernetes readiness probe.
    
    Returns 200 if the application is ready to serve traffic.
    Checks:
    - Database connection
    - Critical dependencies
    
    If this fails, Kubernetes will stop sending traffic to the pod.
    """
    # Check database
    db_health = check_database_health()
    
    if db_health["status"] != "healthy":
        return Response(
            content='{"status": "not_ready", "reason": "database_unhealthy"}',
            status_code=503,
            media_type="application/json"
        )
    
    return {
        "status": "ready",
        "database": "connected",
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/health/detailed", summary="Detailed health check")
async def detailed_health(db: Session = Depends(get_db)):
    """
    Detailed health check with component status.
    
    Returns status of all system components:
    - Application
    - Database
    - System resources
    """
    db_health = check_database_health()
    
    # System metrics
    cpu_percent = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    return {
        "status": "healthy" if db_health["status"] == "healthy" else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "uptime_seconds": time.time() - app_start_time,
        "components": {
            "database": db_health,
            "system": {
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_available_mb": memory.available / (1024 * 1024),
                "disk_percent": disk.percent,
                "disk_free_gb": disk.free / (1024 * 1024 * 1024)
            }
        }
    }


# Application metrics
@router.get("/app", summary="Application metrics")
async def application_metrics(db: Session = Depends(get_db)):
    """
    Application-level metrics.
    
    Returns:
    - User statistics
    - Token statistics
    - Activity statistics
    """
    # User metrics
    total_users = db.query(UserModel).count()
    active_users = db.query(UserModel).filter(UserModel.disabled == False).count()
    users_by_role = {}
    for role in ["admin", "manager", "user", "viewer"]:
        count = db.query(UserModel).filter(UserModel.role == role).count()
        users_by_role[role] = count
    
    # Token metrics
    total_refresh_tokens = db.query(RefreshTokenModel).count()
    active_refresh_tokens = db.query(RefreshTokenModel).filter(
        RefreshTokenModel.revoked == False
    ).count()
    blacklisted_tokens = db.query(TokenBlacklistModel).count()
    
    # Activity metrics (last 24 hours)
    last_24h = datetime.utcnow() - timedelta(hours=24)
    recent_activities = db.query(ActivityLogModel).filter(
        ActivityLogModel.timestamp >= last_24h
    ).count()
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "users": {
            "total": total_users,
            "active": active_users,
            "by_role": users_by_role
        },
        "tokens": {
            "refresh_tokens_total": total_refresh_tokens,
            "refresh_tokens_active": active_refresh_tokens,
            "blacklisted_tokens": blacklisted_tokens
        },
        "activity": {
            "last_24h": recent_activities
        }
    }


@router.get("/prometheus", summary="Prometheus metrics", response_class=Response)
async def prometheus_metrics(db: Session = Depends(get_db)):
    """
    Prometheus-compatible metrics endpoint.
    
    Returns metrics in Prometheus text format:
    - orchestrium_users_total
    - orchestrium_users_active
    - orchestrium_tokens_active
    - orchestrium_activities_24h
    - orchestrium_uptime_seconds
    """
    # Gather metrics
    total_users = db.query(UserModel).count()
    active_users = db.query(UserModel).filter(UserModel.disabled == False).count()
    active_tokens = db.query(RefreshTokenModel).filter(
        RefreshTokenModel.revoked == False
    ).count()
    
    last_24h = datetime.utcnow() - timedelta(hours=24)
    recent_activities = db.query(ActivityLogModel).filter(
        ActivityLogModel.timestamp >= last_24h
    ).count()
    
    uptime = time.time() - app_start_time
    
    # System metrics
    cpu_percent = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()
    
    # Format as Prometheus metrics
    metrics = f"""# HELP orchestrium_users_total Total number of users
# TYPE orchestrium_users_total gauge
orchestrium_users_total {total_users}

# HELP orchestrium_users_active Number of active (non-disabled) users
# TYPE orchestrium_users_active gauge
orchestrium_users_active {active_users}

# HELP orchestrium_tokens_active Number of active refresh tokens
# TYPE orchestrium_tokens_active gauge
orchestrium_tokens_active {active_tokens}

# HELP orchestrium_activities_24h Number of activities in last 24 hours
# TYPE orchestrium_activities_24h gauge
orchestrium_activities_24h {recent_activities}

# HELP orchestrium_uptime_seconds Application uptime in seconds
# TYPE orchestrium_uptime_seconds counter
orchestrium_uptime_seconds {uptime:.2f}

# HELP orchestrium_cpu_percent CPU usage percentage
# TYPE orchestrium_cpu_percent gauge
orchestrium_cpu_percent {cpu_percent}

# HELP orchestrium_memory_percent Memory usage percentage
# TYPE orchestrium_memory_percent gauge
orchestrium_memory_percent {memory.percent}
"""
    
    return Response(content=metrics, media_type="text/plain")


@router.get("/activity/summary", summary="Activity summary")
async def activity_summary(
    db: Session = Depends(get_db),
    hours: int = 24
):
    """
    Activity summary for the last N hours.
    
    Args:
        hours: Number of hours to look back (default: 24)
    
    Returns:
        Activity breakdown by action type
    """
    from collections import Counter
    
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    
    activities = db.query(ActivityLogModel).filter(
        ActivityLogModel.timestamp >= cutoff
    ).all()
    
    # Count by action
    action_counts = Counter(activity.action for activity in activities)
    
    # Count by user
    user_counts = Counter(activity.username for activity in activities)
    
    return {
        "period_hours": hours,
        "total_activities": len(activities),
        "by_action": dict(action_counts),
        "by_user": dict(user_counts.most_common(10)),
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/system", summary="System metrics")
async def system_metrics():
    """
    System resource metrics.
    
    Returns:
    - CPU usage
    - Memory usage
    - Disk usage
    - Network statistics (if available)
    """
    cpu_percent = psutil.cpu_percent(interval=0.1)
    cpu_count = psutil.cpu_count()
    
    memory = psutil.virtual_memory()
    
    disk = psutil.disk_usage('/')
    
    # Network stats
    try:
        net_io = psutil.net_io_counters()
        network = {
            "bytes_sent": net_io.bytes_sent,
            "bytes_recv": net_io.bytes_recv,
            "packets_sent": net_io.packets_sent,
            "packets_recv": net_io.packets_recv
        }
    except:
        network = None
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "cpu": {
            "percent": cpu_percent,
            "count": cpu_count
        },
        "memory": {
            "total_mb": memory.total / (1024 * 1024),
            "available_mb": memory.available / (1024 * 1024),
            "used_mb": memory.used / (1024 * 1024),
            "percent": memory.percent
        },
        "disk": {
            "total_gb": disk.total / (1024 * 1024 * 1024),
            "used_gb": disk.used / (1024 * 1024 * 1024),
            "free_gb": disk.free / (1024 * 1024 * 1024),
            "percent": disk.percent
        },
        "network": network
    }


@router.get("/database", summary="Database metrics")
async def database_metrics(db: Session = Depends(get_db)):
    """
    Database-specific metrics.
    
    Returns:
    - Table row counts
    - Database size (if available)
    - Connection pool status
    """
    # Count rows in each table
    user_count = db.query(UserModel).count()
    activity_log_count = db.query(ActivityLogModel).count()
    refresh_token_count = db.query(RefreshTokenModel).count()
    blacklist_count = db.query(TokenBlacklistModel).count()
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "tables": {
            "users": user_count,
            "activity_logs": activity_log_count,
            "refresh_tokens": refresh_token_count,
            "token_blacklist": blacklist_count
        },
        "health": check_database_health()
    }
