#!/usr/bin/env python3
"""
Basic test for the add function - this might be what "add関数のテスト" refers to
"""
from src.utils.calculator import add

def test_basic_add():
    # Basic integer addition
    assert add(2, 3) == 5
    assert add(0, 0) == 0
    assert add(-1, 1) == 0
    assert add(100, 200) == 300
    
    # Basic float addition
    assert abs(add(0.1, 0.2) - 0.3) < 1e-10
    assert add(1.5, 2.5) == 4.0
    
    print("All basic add tests passed!")

if __name__ == "__main__":
    test_basic_add()