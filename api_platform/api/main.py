from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import auth
from .vibe_logging import get_vibe_logger
import os
import subprocess
from datetime import datetime

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Multi-AI Orchestrium API",
    description="API for Multi-AI Orchestration Platform",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, change this to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth")

# Initialize VibeLogger
vibe = get_vibe_logger()

@app.get("/")
def read_root():
    return {"message": "Welcome to Multi-AI Orchestrium API"}

@app.get("/health")
def health_check():
    """
    Basic health check endpoint
    """
    return {"status": "healthy", "service": "auth-api"}

@app.get("/health/detailed")
def detailed_health_check():
    """
    Detailed health check including Multi-AI system components
    """
    health_status = {
        "timestamp": datetime.utcnow().isoformat(),
        "service": "auth-api",
        "status": "healthy",
        "components": {
            "database": check_database_health(),
            "vibe_logger": check_vibelogger_health(),
            "multi_ai_system": check_multi_ai_health()
        }
    }
    
    # Determine overall status
    component_statuses = [comp["status"] for comp in health_status["components"].values()]
    if all(s == "healthy" for s in component_statuses):
        health_status["status"] = "healthy"
    elif any(s == "unhealthy" for s in component_statuses):
        health_status["status"] = "unhealthy"
    else:
        health_status["status"] = "degraded"
    
    # Log health check
    vibe.log(
        event_type="api.health_check",
        action="detailed_health_check",
        metadata=health_status,
        human_note=f"詳細ヘルスチェック実行: {health_status['status']}",
        ai_todo="monitor_system_health,alert_if_unhealthy"
    )
    
    return health_status

def check_database_health() -> dict:
    """Check database connectivity"""
    try:
        # Try to execute a simple query
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "message": "Database connection successful"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"Database connection failed: {str(e)}"
        }

def check_vibelogger_health() -> dict:
    """Check VibeLogger availability"""
    try:
        log_dir = vibe.log_dir
        if log_dir.exists() and log_dir.is_dir():
            # Check if we can write to log directory
            test_file = log_dir / ".health_check"
            test_file.touch()
            test_file.unlink()
            return {
                "status": "healthy",
                "message": "VibeLogger operational",
                "log_dir": str(log_dir)
            }
        else:
            return {
                "status": "degraded",
                "message": "Log directory not accessible",
                "log_dir": str(log_dir)
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"VibeLogger check failed: {str(e)}"
        }

def check_multi_ai_health() -> dict:
    """Check Multi-AI system availability"""
    try:
        # Detect project root
        project_root = os.getenv("PROJECT_ROOT")
        if not project_root:
            # Try to detect from current location
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.abspath(os.path.join(current_dir, "../.."))
        
        health_info = {
            "status": "unknown",
            "message": "",
            "components": {}
        }
        
        # Check if core directories exist
        core_dirs = ["bin", "scripts", "config", "logs"]
        existing_dirs = []
        missing_dirs = []
        
        for dir_name in core_dirs:
            dir_path = os.path.join(project_root, dir_name)
            if os.path.isdir(dir_path):
                existing_dirs.append(dir_name)
            else:
                missing_dirs.append(dir_name)
        
        health_info["components"]["directories"] = {
            "existing": existing_dirs,
            "missing": missing_dirs
        }
        
        # Check if key scripts are executable
        key_scripts = [
            "bin/claude-wrapper.sh",
            "bin/gemini-wrapper.sh",
            "scripts/orchestrate/orchestrate-multi-ai.sh"
        ]
        
        executable_scripts = []
        non_executable_scripts = []
        
        for script in key_scripts:
            script_path = os.path.join(project_root, script)
            if os.path.isfile(script_path) and os.access(script_path, os.X_OK):
                executable_scripts.append(script)
            else:
                non_executable_scripts.append(script)
        
        health_info["components"]["scripts"] = {
            "executable": executable_scripts,
            "non_executable": non_executable_scripts
        }
        
        # Check if VibeLogger library is available
        vibe_logger_path = os.path.join(project_root, "bin/vibe-logger-lib.sh")
        health_info["components"]["vibe_logger_lib"] = {
            "available": os.path.isfile(vibe_logger_path),
            "path": vibe_logger_path
        }
        
        # Determine overall status
        if len(missing_dirs) == 0 and len(non_executable_scripts) == 0:
            health_info["status"] = "healthy"
            health_info["message"] = "Multi-AI system components operational"
        elif len(existing_dirs) > 0:
            health_info["status"] = "degraded"
            health_info["message"] = f"Some components missing: {', '.join(missing_dirs + non_executable_scripts)}"
        else:
            health_info["status"] = "unhealthy"
            health_info["message"] = "Multi-AI system not properly configured"
        
        return health_info
        
    except Exception as e:
        return {
            "status": "error",
            "message": f"Health check failed: {str(e)}"
        }

