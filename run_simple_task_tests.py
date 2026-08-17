#!/usr/bin/env python3
"""
Test runner for simple task system tests
"""

import subprocess
import sys

def run_test(test_name, test_file):
    print(f"\n{'='*50}")
    print(f"Running {test_name}")
    print(f"{'='*50}")
    
    result = subprocess.run([sys.executable, test_file], 
                          capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✓ {test_name} PASSED")
        print(result.stdout)
    else:
        print(f"✗ {test_name} FAILED")
        print("STDOUT:", result.stdout)
        print("STDERR:", result.stderr)
    
    return result.returncode == 0


def main():
    print("Simple Task System - Test Runner")
    print("="*50)
    
    tests = [
        ("Basic Task System Test", "test_simple_task_system.py"),
        ("Comprehensive Task System Test", "test_simple_task_comprehensive.py")
    ]
    
    all_passed = True
    
    for test_name, test_file in tests:
        if not run_test(test_name, test_file):
            all_passed = False
    
    print("\n" + "="*50)
    if all_passed:
        print("✓ ALL TESTS PASSED!")
    else:
        print("✗ SOME TESTS FAILED!")
    print("="*50)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())