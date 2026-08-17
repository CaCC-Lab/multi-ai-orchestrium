"""
VibeLogger Integration for FastAPI Authentication API
Version: 1.0.0
Purpose: Bridge Python FastAPI logs to VibeLogger JSONL format
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional
import subprocess

class VibeLogger:
    """
    Python wrapper for VibeLogger integration
    Writes structured logs in VibeLogger JSONL format
    """
    
    def __init__(self, log_dir: Optional[str] = None, tool_name: str = "AuthAPI"):
        """
        Initialize VibeLogger
        
        Args:
            log_dir: Directory for log files (defaults to PROJECT_ROOT/logs/vibe/YYYYMMDD)
            tool_name: Tool identifier for logs
        """
        self.tool_name = tool_name
        
        # Detect project root
        if log_dir:
            self.log_dir = Path(log_dir)
        else:
            project_root = Path(__file__).parent.parent.parent.parent
            today = datetime.now().strftime("%Y%m%d")
            self.log_dir = project_root / "logs" / "vibe" / today
        
        # Create log directory if not exists
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
    def _get_log_file(self) -> Path:
        """Get current hour's log file path"""
        hour = datetime.now().strftime("%H")
        return self.log_dir / f"{self.tool_name}_{hour}.jsonl"
    
    def log(
        self,
        event_type: str,
        action: str,
        metadata: Dict[str, Any],
        human_note: str,
        ai_todo: str = "",
        tool_name: Optional[str] = None
    ):
        """
        Core logging function
        
        Args:
            event_type: Event type (e.g., "auth.login", "auth.register")
            action: Action identifier
            metadata: Structured metadata dictionary
            human_note: Human-readable note
            ai_todo: AI-actionable todo items (optional)
            tool_name: Override tool name (optional)
        """
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        runid = f"{tool_name or self.tool_name}_{int(datetime.now().timestamp())}_{os.getpid()}"
        
        log_entry = {
            "timestamp": timestamp,
            "runid": runid,
            "event": event_type,
            "action": action,
            "metadata": metadata,
            "human_note": human_note,
            "ai_context": {
                "tool": tool_name or self.tool_name,
                "integration": "7AI",
                "todo": ai_todo
            }
        }
        
        # Write to JSONL file
        log_file = self._get_log_file()
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
    
    # Authentication-specific log methods
    
    def log_auth_start(self, username: str, ip_address: str, auth_method: str = "password"):
        """Log authentication attempt start"""
        self.log(
            event_type="auth.login.start",
            action="authentication_attempt",
            metadata={
                "username": username,
                "ip_address": ip_address,
                "auth_method": auth_method,
                "timestamp": int(datetime.now().timestamp())
            },
            human_note=f"認証試行開始: {username} from {ip_address}",
            ai_todo="validate_credentials,check_rate_limit,verify_user_status"
        )
    
    def log_auth_success(
        self,
        username: str,
        ip_address: str,
        duration_ms: int,
        token_expires_in: int
    ):
        """Log successful authentication"""
        self.log(
            event_type="auth.login.success",
            action="authentication_success",
            metadata={
                "username": username,
                "ip_address": ip_address,
                "duration_ms": duration_ms,
                "token_expires_in": token_expires_in
            },
            human_note=f"認証成功: {username} ({duration_ms}ms)",
            ai_todo="issue_token,log_activity,update_last_login"
        )
    
    def log_auth_failure(
        self,
        username: str,
        ip_address: str,
        reason: str,
        remaining_attempts: Optional[int] = None
    ):
        """Log failed authentication"""
        self.log(
            event_type="auth.login.failure",
            action="authentication_failure",
            metadata={
                "username": username,
                "ip_address": ip_address,
                "reason": reason,
                "remaining_attempts": remaining_attempts
            },
            human_note=f"認証失敗: {username} - {reason}",
            ai_todo="increment_failure_count,check_lockout,alert_if_suspicious"
        )
    
    def log_user_registration(
        self,
        email: str,
        role: str,
        ip_address: str,
        success: bool
    ):
        """Log user registration"""
        event_type = "auth.register.success" if success else "auth.register.failure"
        self.log(
            event_type=event_type,
            action="user_registration",
            metadata={
                "email": email,
                "role": role,
                "ip_address": ip_address,
                "success": success,
                "timestamp": int(datetime.now().timestamp())
            },
            human_note=f"ユーザー登録: {email} - {'成功' if success else '失敗'}",
            ai_todo="create_user,send_welcome_email,initialize_profile"
        )
    
    def log_password_change(
        self,
        username: str,
        ip_address: str,
        success: bool,
        reason: Optional[str] = None
    ):
        """Log password change attempt"""
        event_type = "auth.password.change.success" if success else "auth.password.change.failure"
        self.log(
            event_type=event_type,
            action="password_change",
            metadata={
                "username": username,
                "ip_address": ip_address,
                "success": success,
                "reason": reason or ""
            },
            human_note=f"パスワード変更: {username} - {'成功' if success else '失敗'}",
            ai_todo="validate_old_password,hash_new_password,invalidate_tokens"
        )
    
    def log_token_refresh(
        self,
        username: str,
        token_type: str,
        expires_in: int
    ):
        """Log token refresh"""
        self.log(
            event_type="auth.token.refresh",
            action="token_refresh",
            metadata={
                "username": username,
                "token_type": token_type,
                "expires_in": expires_in,
                "timestamp": int(datetime.now().timestamp())
            },
            human_note=f"トークン更新: {username} ({token_type})",
            ai_todo="validate_refresh_token,issue_new_token,update_expiry"
        )
    
    def log_rate_limit_exceeded(
        self,
        ip_address: str,
        endpoint: str,
        attempts: int,
        window_minutes: int
    ):
        """Log rate limit exceeded"""
        self.log(
            event_type="auth.rate_limit.exceeded",
            action="rate_limit_violation",
            metadata={
                "ip_address": ip_address,
                "endpoint": endpoint,
                "attempts": attempts,
                "window_minutes": window_minutes
            },
            human_note=f"レート制限超過: {ip_address} - {attempts}回 ({window_minutes}分間)",
            ai_todo="block_request,increment_violation_count,alert_if_ddos"
        )
    
    def log_account_locked(
        self,
        username: str,
        ip_address: str,
        lock_duration_minutes: int,
        failed_attempts: int
    ):
        """Log account lockout"""
        self.log(
            event_type="auth.account.locked",
            action="account_lockout",
            metadata={
                "username": username,
                "ip_address": ip_address,
                "lock_duration_minutes": lock_duration_minutes,
                "failed_attempts": failed_attempts
            },
            human_note=f"アカウントロック: {username} - {failed_attempts}回の失敗試行",
            ai_todo="lock_account,send_alert_email,log_security_event"
        )
    
    def log_api_request(
        self,
        method: str,
        path: str,
        status_code: int,
        duration_ms: int,
        ip_address: str,
        user: Optional[str] = None
    ):
        """Log API request"""
        self.log(
            event_type="api.request",
            action="http_request",
            metadata={
                "method": method,
                "path": path,
                "status_code": status_code,
                "duration_ms": duration_ms,
                "ip_address": ip_address,
                "user": user or "anonymous"
            },
            human_note=f"API: {method} {path} - {status_code} ({duration_ms}ms)",
            ai_todo="process_request,validate_auth,return_response"
        )
    
    def log_security_event(
        self,
        event_type: str,
        username: str,
        ip_address: str,
        details: Dict[str, Any],
        severity: str = "medium"
    ):
        """Log security-related events"""
        self.log(
            event_type=f"security.{event_type}",
            action="security_event",
            metadata={
                "username": username,
                "ip_address": ip_address,
                "severity": severity,
                "details": details
            },
            human_note=f"セキュリティイベント: {event_type} - {username}",
            ai_todo="analyze_threat,update_security_log,alert_if_critical"
        )


# Global VibeLogger instance
_vibe_logger = None

def get_vibe_logger() -> VibeLogger:
    """Get or create global VibeLogger instance"""
    global _vibe_logger
    if _vibe_logger is None:
        _vibe_logger = VibeLogger()
    return _vibe_logger
