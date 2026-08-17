#!/usr/bin/env bash
# auth-api-helper.sh - Authentication API Helper for Multi-AI Workflows
# Version: 1.0.0
# Purpose: Provide CLI interface for AI workflows to interact with Auth API
# Integration: Multi-AI Orchestrium 7AI System

set -euo pipefail

# ============================================================================
# Configuration
# ============================================================================

# Detect project root
if [[ -n "${PROJECT_ROOT:-}" ]]; then
    AUTH_API_PROJECT_ROOT="$PROJECT_ROOT"
else
    AUTH_API_PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
fi

# Load VibeLogger
if [[ -f "$AUTH_API_PROJECT_ROOT/bin/vibe-logger-lib.sh" ]]; then
    source "$AUTH_API_PROJECT_ROOT/bin/vibe-logger-lib.sh"
fi

# Default API base URL
AUTH_API_BASE_URL="${AUTH_API_BASE_URL:-http://localhost:8000/api/v1/auth}"
AUTH_API_TIMEOUT="${AUTH_API_TIMEOUT:-30}"

# Token storage (in-memory for CLI)
AUTH_TOKEN_FILE="${AUTH_TOKEN_FILE:-$HOME/.multi-ai-orchestrium-token}"

# ============================================================================
# Helper Functions
# ============================================================================

# Print colored output
print_success() {
    echo -e "\033[0;32m[✓]\033[0m $*"
}

print_error() {
    echo -e "\033[0;31m[✗]\033[0m $*" >&2
}

print_info() {
    echo -e "\033[0;34m[i]\033[0m $*"
}

print_warning() {
    echo -e "\033[0;33m[!]\033[0m $*"
}

# Check if Auth API is running
check_api_availability() {
    local base_url="${1:-$AUTH_API_BASE_URL}"
    local health_url="${base_url%/api/v1/auth}/health"
    
    if command -v curl >/dev/null 2>&1; then
        if curl -sf --max-time 5 "$health_url" >/dev/null 2>&1; then
            return 0
        fi
    fi
    return 1
}

# Make API request
api_request() {
    local method="$1"
    local endpoint="$2"
    local data="${3:-}"
    local auth_header="${4:-}"
    
    local url="$AUTH_API_BASE_URL/$endpoint"
    local curl_args=(-X "$method" -H "Content-Type: application/json" --max-time "$AUTH_API_TIMEOUT")
    
    if [[ -n "$auth_header" ]]; then
        curl_args+=(-H "Authorization: Bearer $auth_header")
    fi
    
    if [[ -n "$data" ]]; then
        curl_args+=(-d "$data")
    fi
    
    # Execute request
    local response
    local http_code
    
    response=$(curl -s -w "\n%{http_code}" "${curl_args[@]}" "$url")
    http_code=$(echo "$response" | tail -n 1)
    local body=$(echo "$response" | sed '$d')
    
    echo "$http_code|$body"
}

# ============================================================================
# Authentication Operations
# ============================================================================

# Register new user
auth_register() {
    local email="$1"
    local password="$2"
    local role="${3:-USER}"
    
    print_info "Registering user: $email (role: $role)"
    
    local json_data
    json_data=$(cat <<EOF
{
  "email": "$email",
  "password": "$password",
  "role": "$role"
}
EOF
)
    
    local result
    result=$(api_request "POST" "register" "$json_data")
    
    local http_code="${result%%|*}"
    local body="${result#*|}"
    
    if [[ "$http_code" == "200" ]]; then
        print_success "User registered successfully: $email"
        echo "$body" | jq -r '.email' 2>/dev/null || echo "$body"
        
        # VibeLogger
        if command -v vibe_log >/dev/null 2>&1; then
            vibe_log "auth_api.register" "user_registration" \
                "{\"email\": \"$email\", \"role\": \"$role\", \"success\": true}" \
                "ユーザー登録成功: $email" \
                "store_user_data,send_welcome_email" \
                "AuthAPI-CLI"
        fi
        
        return 0
    else
        print_error "Registration failed (HTTP $http_code): $body"
        
        # VibeLogger
        if command -v vibe_log >/dev/null 2>&1; then
            vibe_log "auth_api.register" "user_registration_failed" \
                "{\"email\": \"$email\", \"role\": \"$role\", \"success\": false, \"http_code\": $http_code}" \
                "ユーザー登録失敗: $email (HTTP $http_code)" \
                "check_error,retry_or_alert" \
                "AuthAPI-CLI"
        fi
        
        return 1
    fi
}

# Login and get token
auth_login() {
    local username="$1"
    local password="$2"
    
    print_info "Logging in as: $username"
    
    local result
    result=$(curl -s -w "\n%{http_code}" \
        -X POST \
        -H "Content-Type: application/x-www-form-urlencoded" \
        -d "username=$username&password=$password" \
        --max-time "$AUTH_API_TIMEOUT" \
        "$AUTH_API_BASE_URL/token")
    
    local http_code="${result##*$'\n'}"
    local body="${result%$'\n'*}"
    
    if [[ "$http_code" == "200" ]]; then
        local access_token
        access_token=$(echo "$body" | jq -r '.access_token' 2>/dev/null)
        
        if [[ -n "$access_token" && "$access_token" != "null" ]]; then
            # Store token
            echo "$access_token" > "$AUTH_TOKEN_FILE"
            chmod 600 "$AUTH_TOKEN_FILE"
            
            print_success "Login successful: $username"
            print_info "Token stored in: $AUTH_TOKEN_FILE"
            
            # VibeLogger
            if command -v vibe_log >/dev/null 2>&1; then
                vibe_log "auth_api.login" "authentication_success" \
                    "{\"username\": \"$username\", \"success\": true}" \
                    "ログイン成功: $username" \
                    "store_token,initialize_session" \
                    "AuthAPI-CLI"
            fi
            
            echo "$access_token"
            return 0
        fi
    fi
    
    print_error "Login failed (HTTP $http_code): $body"
    
    # VibeLogger
    if command -v vibe_log >/dev/null 2>&1; then
        vibe_log "auth_api.login" "authentication_failed" \
            "{\"username\": \"$username\", \"success\": false, \"http_code\": $http_code}" \
            "ログイン失敗: $username (HTTP $http_code)" \
            "check_credentials,alert_if_suspicious" \
            "AuthAPI-CLI"
    fi
    
    return 1
}

# Get current user info
auth_me() {
    local token="${1:-}"
    
    if [[ -z "$token" && -f "$AUTH_TOKEN_FILE" ]]; then
        token=$(cat "$AUTH_TOKEN_FILE")
    fi
    
    if [[ -z "$token" ]]; then
        print_error "No authentication token found. Please login first."
        return 1
    fi
    
    print_info "Fetching current user info..."
    
    local result
    result=$(api_request "GET" "me" "" "$token")
    
    local http_code="${result%%|*}"
    local body="${result#*|}"
    
    if [[ "$http_code" == "200" ]]; then
        print_success "User info retrieved"
        echo "$body" | jq '.' 2>/dev/null || echo "$body"
        return 0
    else
        print_error "Failed to get user info (HTTP $http_code): $body"
        return 1
    fi
}

# Refresh token
auth_refresh() {
    local refresh_token="${1:-}"
    
    if [[ -z "$refresh_token" ]]; then
        print_error "Refresh token required"
        return 1
    fi
    
    print_info "Refreshing access token..."
    
    local json_data="{\"refresh_token\": \"$refresh_token\"}"
    local result
    result=$(api_request "POST" "refresh" "$json_data")
    
    local http_code="${result%%|*}"
    local body="${result#*|}"
    
    if [[ "$http_code" == "200" ]]; then
        local access_token
        access_token=$(echo "$body" | jq -r '.access_token' 2>/dev/null)
        
        if [[ -n "$access_token" && "$access_token" != "null" ]]; then
            echo "$access_token" > "$AUTH_TOKEN_FILE"
            print_success "Token refreshed successfully"
            
            # VibeLogger
            if command -v vibe_log >/dev/null 2>&1; then
                vibe_log "auth_api.refresh" "token_refresh_success" \
                    "{\"success\": true}" \
                    "トークン更新成功" \
                    "update_token_storage" \
                    "AuthAPI-CLI"
            fi
            
            echo "$access_token"
            return 0
        fi
    fi
    
    print_error "Token refresh failed (HTTP $http_code): $body"
    return 1
}

# Logout
auth_logout() {
    local token="${1:-}"
    
    if [[ -z "$token" && -f "$AUTH_TOKEN_FILE" ]]; then
        token=$(cat "$AUTH_TOKEN_FILE")
    fi
    
    if [[ -z "$token" ]]; then
        print_warning "No token found, nothing to logout"
        return 0
    fi
    
    print_info "Logging out..."
    
    local result
    result=$(api_request "POST" "logout" "" "$token")
    
    local http_code="${result%%|*}"
    
    # Remove token file regardless of API response
    if [[ -f "$AUTH_TOKEN_FILE" ]]; then
        rm -f "$AUTH_TOKEN_FILE"
    fi
    
    if [[ "$http_code" == "200" ]]; then
        print_success "Logout successful"
        
        # VibeLogger
        if command -v vibe_log >/dev/null 2>&1; then
            vibe_log "auth_api.logout" "logout_success" \
                "{\"success\": true}" \
                "ログアウト成功" \
                "clear_session,cleanup_token" \
                "AuthAPI-CLI"
        fi
        
        return 0
    else
        print_warning "Logout API call failed, but token removed locally"
        return 0
    fi
}

# ============================================================================
# AI Workflow Integration Functions
# ============================================================================

# Authenticate for AI workflow
# Returns token on stdout for use in workflows
ai_workflow_auth() {
    local username="${AI_WORKFLOW_USER:-admin@example.com}"
    local password="${AI_WORKFLOW_PASSWORD:-}"
    
    if [[ -z "$password" ]]; then
        print_error "AI_WORKFLOW_PASSWORD environment variable not set"
        return 1
    fi
    
    # Check API availability
    if ! check_api_availability; then
        print_error "Auth API is not available at $AUTH_API_BASE_URL"
        print_info "Please start the API server: cd api_platform && uvicorn api.main:app"
        return 1
    fi
    
    # Login and return token
    auth_login "$username" "$password"
}

# Execute authenticated API call from AI workflow
ai_workflow_api_call() {
    local method="$1"
    local endpoint="$2"
    local data="${3:-}"
    
    # Get token
    local token
    if [[ -f "$AUTH_TOKEN_FILE" ]]; then
        token=$(cat "$AUTH_TOKEN_FILE")
    else
        print_error "Not authenticated. Run 'ai_workflow_auth' first."
        return 1
    fi
    
    # Make request
    local result
    result=$(api_request "$method" "$endpoint" "$data" "$token")
    
    local http_code="${result%%|*}"
    local body="${result#*|}"
    
    echo "$body"
    
    if [[ "$http_code" =~ ^2[0-9]{2}$ ]]; then
        return 0
    else
        return 1
    fi
}

# ============================================================================
# CLI Interface
# ============================================================================

# Show usage
show_usage() {
    cat <<EOF
Auth API Helper for Multi-AI Orchestrium
Version: 1.0.0

Usage: $0 <command> [arguments]

Commands:
  register <email> <password> [role]  - Register new user
  login <username> <password>         - Login and get token
  me [token]                          - Get current user info
  refresh <refresh_token>             - Refresh access token
  logout [token]                      - Logout and remove token
  check                               - Check API availability
  
AI Workflow Commands:
  ai-auth                             - Authenticate for AI workflow
  ai-call <method> <endpoint> [data]  - Make authenticated API call

Environment Variables:
  AUTH_API_BASE_URL      - API base URL (default: http://localhost:8000/api/v1/auth)
  AUTH_API_TIMEOUT       - Request timeout in seconds (default: 30)
  AUTH_TOKEN_FILE        - Token storage file (default: ~/.multi-ai-orchestrium-token)
  AI_WORKFLOW_USER       - Username for AI workflows (default: admin@example.com)
  AI_WORKFLOW_PASSWORD   - Password for AI workflows (required for ai-auth)

Examples:
  # Register new user
  $0 register user@example.com mypassword123 USER
  
  # Login
  $0 login user@example.com mypassword123
  
  # Get user info
  $0 me
  
  # AI workflow authentication
  export AI_WORKFLOW_PASSWORD="secure-password"
  $0 ai-auth
  
  # AI workflow API call
  $0 ai-call GET "me"
  
EOF
}

# Main CLI handler
main() {
    if [[ $# -eq 0 ]]; then
        show_usage
        exit 1
    fi
    
    local command="$1"
    shift
    
    case "$command" in
        register)
            if [[ $# -lt 2 ]]; then
                print_error "Usage: $0 register <email> <password> [role]"
                exit 1
            fi
            auth_register "$@"
            ;;
        login)
            if [[ $# -lt 2 ]]; then
                print_error "Usage: $0 login <username> <password>"
                exit 1
            fi
            auth_login "$@"
            ;;
        me)
            auth_me "$@"
            ;;
        refresh)
            if [[ $# -lt 1 ]]; then
                print_error "Usage: $0 refresh <refresh_token>"
                exit 1
            fi
            auth_refresh "$@"
            ;;
        logout)
            auth_logout "$@"
            ;;
        check)
            if check_api_availability; then
                print_success "Auth API is available at $AUTH_API_BASE_URL"
                exit 0
            else
                print_error "Auth API is not available at $AUTH_API_BASE_URL"
                exit 1
            fi
            ;;
        ai-auth)
            ai_workflow_auth
            ;;
        ai-call)
            if [[ $# -lt 2 ]]; then
                print_error "Usage: $0 ai-call <method> <endpoint> [data]"
                exit 1
            fi
            ai_workflow_api_call "$@"
            ;;
        help|--help|-h)
            show_usage
            exit 0
            ;;
        *)
            print_error "Unknown command: $command"
            show_usage
            exit 1
            ;;
    esac
}

# Export functions for sourcing
export -f auth_register
export -f auth_login
export -f auth_me
export -f auth_refresh
export -f auth_logout
export -f ai_workflow_auth
export -f ai_workflow_api_call
export -f check_api_availability
export -f api_request

# Run main if executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi
