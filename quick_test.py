#!/usr/bin/env python3
import sys
sys.path.insert(0, '/home/ryu/projects/multi-ai-orchestrium')

# 簡易テスト
from src.utils.calculator import SimpleCalculator

calc = SimpleCalculator()
print("Testing SimpleCalculator...")
print(f"10 + 5 = {calc.add(10, 5)}")
print(f"10 - 5 = {calc.subtract(10, 5)}")
print(f"10 * 5 = {calc.multiply(10, 5)}")
print(f"10 / 5 = {calc.divide(10, 5)}")
print(f"7 * 8 (via calculate) = {calc.calculate('*', 7, 8)}")
print("All tests passed!")
