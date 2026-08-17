#!/usr/bin/env python3
"""
Authentication API Implementation Verification Script
Verifies that all components are properly implemented and configured
"""

import sys
from pathlib import Path
from typing import Tuple, List

# Colors for output
class Colors:
    GREEN = '\033[0;32m'
    RED = '\033[0;31m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    NC = '\033[0m'

def log_info(msg: str):
    print(f"{Colors.BLUE}[INFO]{Colors.NC} {msg}")

def log_success(msg: str):
    print(f"{Colors.GREEN}[✓]{Colors.NC} {msg}")

def log_error(msg: str):
    print(f"{Colors.RED}[✗]{Colors.NC} {msg}")

def log_warning(msg: str):
    print(f"{Colors.YELLOW}[!]{Colors.NC} {msg}")

def check_file_exists(filepath: Path, description: str) -> bool:
    """Check if a file exists"""
    if filepath.exists():
        log_success(f"{description}: {filepath}")
        return True
    else:
        log_error(f"{description} not found: {filepath}")
        return False

def check_module_import(module_name: str, description: str) -> bool:
    """Check if a Python module can be imported"""
    try:
        __import__(module_name)
        log_success(f"{description} is installed")
        return True
    except ImportError:
        log_error(f"{description} is not installed")
        return False

def main():
    """Main verification function"""
    print("=" * 70)
    print("Authentication API Implementation Verification")
    print("=" * 70)
    print()
    
    project_root = Path(__file__).parent.parent
    results: List[Tuple[str, bool]] = []
    
    # =========================================================================
    # 1. Check Core API Files
    # =========================================================================
    log_info("Checking core API files...")
    
    api_files = [
        (project_root / "api_platform" / "api" / "main.py", "FastAPI application"),
        (project_root / "api_platform" / "api" / "routers" / "auth.py", "Auth router"),
        (project_root / "api_platform" / "api" / "security.py", "Security module"),
        (project_root / "api_platform" / "api" / "models.py", "Database models"),
        (project_root / "api_platform" / "api" / "schemas.py", "Pydantic schemas"),
        (project_root / "api_platform" / "api" / "database.py", "Database config"),
        (project_root / "api_platform" / "api" / "dependencies.py", "Dependencies"),
        (project_root / "api_platform" / "api" / "exceptions.py", "Custom exceptions"),
    ]
    
    for filepath, description in api_files:
        results.append((f"API: {description}", check_file_exists(filepath, description)))
    
    print()
    
    # =========================================================================
    # 2. Check Test Files
    # =========================================================================
    log_info("Checking test files...")
    
    test_files = [
        (project_root / "tests" / "integration" / "test_auth_api_comprehensive.py", 
         "Comprehensive test suite"),
        (project_root / "tests" / "integration" / "run-auth-api-tests.sh",
         "Bash test runner"),
        (project_root / "tests" / "integration" / "quick_test_auth_api.py",
         "Python quick runner"),
    ]
    
    for filepath, description in test_files:
        results.append((f"Test: {description}", check_file_exists(filepath, description)))
    
    print()
    
    # =========================================================================
    # 3. Check Documentation
    # =========================================================================
    log_info("Checking documentation...")
    
    doc_files = [
        (project_root / "api_platform" / "README.md", "Main README"),
        (project_root / "api_platform" / "QUICKSTART.md", "Quick start guide"),
        (project_root / "AUTH_API.md", "Implementation report"),
    ]
    
    for filepath, description in doc_files:
        results.append((f"Doc: {description}", check_file_exists(filepath, description)))
    
    print()
    
    # =========================================================================
    # 4. Check Helper Scripts
    # =========================================================================
    log_info("Checking helper scripts...")
    
    helper_files = [
        (project_root / "scripts" / "auth-api-helper.sh", "Development helper"),
    ]
    
    for filepath, description in helper_files:
        results.append((f"Helper: {description}", check_file_exists(filepath, description)))
    
    print()
    
    # =========================================================================
    # 5. Check Dependencies
    # =========================================================================
    log_info("Checking Python dependencies...")
    
    dependencies = [
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("sqlalchemy", "SQLAlchemy"),
        ("pydantic", "Pydantic"),
        ("jose", "Python-JOSE (JWT)"),
        ("passlib", "Passlib (password hashing)"),
        ("pytest", "Pytest"),
    ]
    
    for module, description in dependencies:
        results.append((f"Dependency: {description}", check_module_import(module, description)))
    
    print()
    
    # =========================================================================
    # 6. Check Test Suite Content
    # =========================================================================
    log_info("Analyzing test suite content...")
    
    test_file = project_root / "tests" / "integration" / "test_auth_api_comprehensive.py"
    if test_file.exists():
        content = test_file.read_text()
        
        test_classes = [
            "TestHealthCheck",
            "TestUserRegistration",
            "TestAuthentication",
            "TestTokenRefresh",
            "TestPasswordManagement",
            "TestUserProfileManagement",
            "TestRoleBasedAccessControl",
            "TestSecurityFeatures",
            "TestActivityLogging",
            "TestEdgeCases",
            "TestPerformance",
        ]
        
        for test_class in test_classes:
            if test_class in content:
                log_success(f"Test class found: {test_class}")
                results.append((f"Test class: {test_class}", True))
            else:
                log_error(f"Test class missing: {test_class}")
                results.append((f"Test class: {test_class}", False))
    
    print()
    
    # =========================================================================
    # 7. Summary
    # =========================================================================
    print("=" * 70)
    print("Verification Summary")
    print("=" * 70)
    print()
    
    total = len(results)
    passed = sum(1 for _, success in results if success)
    failed = total - passed
    
    print(f"Total checks: {total}")
    print(f"{Colors.GREEN}Passed: {passed}{Colors.NC}")
    if failed > 0:
        print(f"{Colors.RED}Failed: {failed}{Colors.NC}")
    
    print()
    
    if failed > 0:
        print(f"{Colors.YELLOW}Some checks failed. Please review the output above.{Colors.NC}")
        print()
        print("Failed checks:")
        for name, success in results:
            if not success:
                print(f"  - {name}")
        return 1
    else:
        print(f"{Colors.GREEN}All checks passed! ✅{Colors.NC}")
        print()
        print("Next steps:")
        print("  1. Start the API server:")
        print("     cd api_platform && uvicorn api.main:app --reload")
        print()
        print("  2. Run the tests:")
        print("     pytest tests/integration/test_auth_api_comprehensive.py -v")
        print()
        print("  3. Open API documentation:")
        print("     http://localhost:8000/docs")
        return 0

if __name__ == "__main__":
    sys.exit(main())
