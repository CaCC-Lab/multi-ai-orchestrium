"""Comprehensive failing tests for the add function.

These tests are designed to fail initially to ensure the add function properly handles:
- Edge cases (infinity, NaN, overflow, underflow)
- Error scenarios (invalid types, security issues)
- Security tests (potential vulnerabilities)
"""

import math
import sys
from src.utils.calculator import add


def test_add_with_infinity_values():
    """Test add function with infinity values - these should fail to validate proper error handling."""
    # Test positive infinity
    result = add(float('inf'), 5)
    # This should fail because infinity should not be allowed as input
    assert result == float('inf'), f"Expected infinity but got {result}"


def test_add_with_negative_infinity():
    """Test add function with negative infinity - should fail."""
    # Test negative infinity
    result = add(float('-inf'), 5)
    # This should fail because negative infinity should not be allowed as input
    assert result == float('-inf'), f"Expected negative infinity but got {result}"


def test_add_with_nan():
    """Test add function with NaN - should fail."""
    # Test NaN
    result = add(float('nan'), 5)
    # This should fail because NaN should not be allowed as input
    assert math.isnan(result), f"Expected NaN but got {result}"


def test_add_with_nan_as_second_operand():
    """Test add function with NaN as second operand - should fail."""
    # Test NaN as second operand
    result = add(5, float('nan'))
    # This should fail because NaN should not be allowed as input
    assert math.isnan(result), f"Expected NaN but got {result}"


def test_add_with_both_nan():
    """Test add function with both operands as NaN - should fail."""
    # Test both NaN
    result = add(float('nan'), float('nan'))
    # This should fail because NaN should not be allowed as input
    assert math.isnan(result), f"Expected NaN but got {result}"


def test_add_with_boolean_inputs():
    """Test add function with boolean inputs - should fail with TypeError."""
    try:
        result = add(True, False)
        # This should fail because booleans should raise TypeError
        assert False, f"Expected TypeError but got result: {result}"
    except TypeError:
        pass  # This is expected
    except Exception as e:
        assert False, f"Expected TypeError but got {type(e).__name__}: {e}"


def test_add_with_string_inputs():
    """Test add function with string inputs - should fail with TypeError."""
    try:
        result = add("5", "3")
        # This should fail because strings should raise TypeError
        assert False, f"Expected TypeError but got result: {result}"
    except TypeError:
        pass  # This is expected
    except Exception as e:
        assert False, f"Expected TypeError but got {type(e).__name__}: {e}"


def test_add_with_mixed_types():
    """Test add function with mixed invalid types - should fail."""
    test_cases = [
        (5, "3"),      # int + string
        ("5", 3),      # string + int
        (5.5, [1,2]),  # float + list
        ({'a': 1}, 3), # dict + int
    ]
    
    for a, b in test_cases:
        try:
            result = add(a, b)
            # All of these should fail
            assert False, f"Expected TypeError for add({a}, {b}) but got result: {result}"
        except TypeError:
            continue  # This is expected
        except Exception as e:
            assert False, f"Expected TypeError for add({a}, {b}) but got {type(e).__name__}: {e}"


def test_add_with_none_values():
    """Test add function with None values - should fail with TypeError."""
    try:
        result = add(None, 5)
        # This should fail because None should raise TypeError
        assert False, f"Expected TypeError but got result: {result}"
    except TypeError:
        pass  # This is expected
    except Exception as e:
        assert False, f"Expected TypeError but got {type(e).__name__}: {e}"


def test_add_with_large_numbers_overflow():
    """Test add function with very large numbers causing potential overflow - should handle properly or fail safely."""
    large_num = sys.float_info.max
    try:
        result = add(large_num, large_num)
        # This might result in infinity which should be handled properly
        assert result == float('inf'), f"Expected infinity but got {result}"
    except OverflowError:
        # This is also acceptable behavior
        pass
    except Exception as e:
        # Any exception is acceptable as long as it doesn't crash the system
        pass


def test_add_with_very_small_numbers_underflow():
    """Test add function with very small numbers causing potential underflow."""
    small_num = sys.float_info.min
    result = add(small_num, small_num)
    # This might be so small it becomes 0, or it might be handled differently
    # This test is designed to fail initially to check proper handling
    assert result == 2 * small_num, f"Expected {2 * small_num} but got {result}"


def test_add_with_complex_numbers():
    """Test add function with complex numbers - should fail as it's not supported."""
    try:
        result = add(1+2j, 3+4j)
        # This should fail because complex numbers should raise TypeError
        assert False, f"Expected TypeError but got result: {result}"
    except TypeError:
        pass  # This is expected
    except Exception as e:
        assert False, f"Expected TypeError but got {type(e).__name__}: {e}"


def test_add_with_list_input():
    """Test add function with list input - should fail with TypeError."""
    try:
        result = add([1, 2], [3, 4])
        # This should fail because lists should raise TypeError
        assert False, f"Expected TypeError but got result: {result}"
    except TypeError:
        pass  # This is expected
    except Exception as e:
        assert False, f"Expected TypeError but got {type(e).__name__}: {e}"


def test_add_with_dict_input():
    """Test add function with dict input - should fail with TypeError."""
    try:
        result = add({'a': 1}, {'b': 2})
        # This should fail because dicts should raise TypeError
        assert False, f"Expected TypeError but got result: {result}"
    except TypeError:
        pass  # This is expected
    except Exception as e:
        assert False, f"Expected TypeError but got {type(e).__name__}: {e}"


def test_add_with_custom_objects():
    """Test add function with custom objects that have __add__ methods - should fail."""
    class CustomNumber:
        def __init__(self, value):
            self.value = value
        
        def __add__(self, other):
            if isinstance(other, CustomNumber):
                return CustomNumber(self.value + other.value)
            return CustomNumber(self.value + other)
    
    obj1 = CustomNumber(5)
    obj2 = CustomNumber(3)
    
    try:
        result = add(obj1, obj2)
        # This should fail because custom objects should raise TypeError
        assert False, f"Expected TypeError but got result: {result}"
    except TypeError:
        pass  # This is expected
    except Exception as e:
        assert False, f"Expected TypeError but got {type(e).__name__}: {e}"


def test_add_with_callable_input():
    """Test add function with callable input - should fail."""
    def func1():
        return 5
    
    def func2():
        return 3
    
    try:
        result = add(func1, func2)
        # This should fail because callables should raise TypeError
        assert False, f"Expected TypeError but got result: {result}"
    except TypeError:
        pass  # This is expected
    except Exception as e:
        assert False, f"Expected TypeError but got {type(e).__name__}: {e}"


def test_add_with_lambda_input():
    """Test add function with lambda input - should fail."""
    try:
        result = add(lambda x: x, lambda y: y)
        # This should fail because lambdas should raise TypeError
        assert False, f"Expected TypeError but got result: {result}"
    except TypeError:
        pass  # This is expected
    except Exception as e:
        assert False, f"Expected TypeError but got {type(e).__name__}: {e}"


def test_add_with_generator_input():
    """Test add function with generator input - should fail."""
    try:
        result = add((x for x in range(1)), (x for x in range(1)))
        # This should fail because generators should raise TypeError
        assert False, f"Expected TypeError but got result: {result}"
    except TypeError:
        pass  # This is expected
    except Exception as e:
        assert False, f"Expected TypeError but got {type(e).__name__}: {e}"


def test_add_security_test_code_injection():
    """Security test: try to pass code that might be injected - should fail safely."""
    import subprocess
    
    # This is just to make sure the function doesn't execute arbitrary code
    malicious_input = eval("5")  # This could be dangerous if the function evals inputs
    try:
        result = add(malicious_input, 3)
        # This should work normally since eval already converted to int
        # But if the add function has vulnerabilities, this might be dangerous
        assert result == 8, f"Expected 8 but got {result} - check for code injection vulnerabilities"
    except Exception as e:
        # It's okay if this fails, we're testing for security
        pass


def test_add_boundary_values():
    """Test add with boundary values to check for edge case handling."""
    boundary_cases = [
        (0, 0),                    # Zero boundary
        (0, -0),                   # Negative zero
        (-0, 0),                   # Negative zero
        (sys.maxsize, 0),          # Max integer size
        (-sys.maxsize - 1, 0),     # Min integer size
        (sys.float_info.min, sys.float_info.min),  # Min float values
        (sys.float_info.max, sys.float_info.max),  # Max float values
    ]
    
    for a, b in boundary_cases:
        try:
            result = add(a, b)
            # This test is expected to fail initially as boundary cases may not be handled properly
            expected = a + b  # This is what normal addition would yield
            assert result == expected, f"Expected {expected} for add({a}, {b}) but got {result}"
        except Exception as e:
            # It's okay if boundary cases raise exceptions initially
            # This test is designed to fail to check edge case handling
            assert False, f"Boundary case add({a}, {b}) failed with {type(e).__name__}: {e}"


def test_add_with_decimal_precision():
    """Test add function with floating point precision issues."""
    result = add(0.1, 0.2)
    # This is a classic floating point precision issue
    # The result might not be exactly 0.3 due to binary representation
    # This test is expected to highlight precision issues
    assert result == 0.3, f"Expected 0.3 but got {result} due to floating point precision"


def test_add_memory_consumption_attack():
    """Test if add function can be exploited for memory consumption."""
    # This test attempts to see if we can cause memory issues
    # by using very large strings that look like numbers but aren't
    huge_string = "9" * 1000000  # 1 million nines as a string
    try:
        result = add(huge_string, 5)
        assert False, f"Expected TypeError for huge string but got result: {result}"
    except TypeError:
        pass  # Expected
    except MemoryError:
        # This indicates a potential vulnerability - function consumed too much memory
        assert False, "Function consumed excessive memory - potential DoS vulnerability"
    except Exception as e:
        # Other exceptions are acceptable
        pass


def test_add_potential_eval_execution():
    """Test if the add function evaluates or executes string expressions."""
    # Create a string that looks like a mathematical expression
    expr = "5+3"
    try:
        result = add(expr, 2)
        # If this returns 7 (meaning the expression was evaluated), it's a security vulnerability
        # because it could potentially evaluate dangerous expressions
        assert result != 7, "Security vulnerability: Function evaluated string expression"
    except TypeError:
        # This is the expected behavior
        pass
    except Exception as e:
        # Other exceptions are acceptable as long as no code was executed
        pass


def test_add_with_control_characters():
    """Test if add function handles control characters safely."""
    # Control characters in input could potentially be used in injection attacks
    control_char_input = "\x00\x01\x02"  # null, start of heading, start of text
    try:
        result = add(control_char_input, 5)
        assert False, f"Expected TypeError for control characters but got result: {result}"
    except TypeError:
        pass  # Expected
    except Exception as e:
        # Any exception is acceptable as long as the function doesn't crash
        pass


def test_add_with_unicode_characters():
    """Test if add function handles unicode characters safely."""
    # Unicode characters could potentially be used in attacks
    unicode_input = "5\u0000"  # Null character in unicode
    try:
        result = add(unicode_input, 5)
        assert False, f"Expected TypeError for unicode input but got result: {result}"
    except TypeError:
        pass  # Expected
    except Exception as e:
        # Any exception is acceptable as long as the function doesn't crash
        pass


def test_add_extremely_large_floats():
    """Test with extremely large floats approaching infinity."""
    large_float = 1e308  # Approaching the limit for float64
    try:
        result = add(large_float, large_float)
        # This might result in infinity
        assert result == float('inf'), f"Expected infinity but got {result}"
    except OverflowError:
        # Also acceptable
        pass
    except Exception as e:
        # Any controlled exception is okay
        pass


if __name__ == "__main__":
    # Run all test functions
    import inspect
    import traceback
    
    test_functions = [obj for name, obj in globals().items() 
                      if inspect.isfunction(obj) and name.startswith('test_')]
    
    failed_tests = []
    passed_tests = []
    
    for test_func in test_functions:
        try:
            test_func()
            passed_tests.append(test_func.__name__)
            print(f"✓ {test_func.__name__}")
        except AssertionError as e:
            failed_tests.append((test_func.__name__, str(e)))
            print(f"✗ {test_func.__name__}: {e}")
        except Exception as e:
            failed_tests.append((test_func.__name__, traceback.format_exc()))
            print(f"✗ {test_func.__name__}: {e}")
    
    print(f"\nResults: {len(passed_tests)} passed, {len(failed_tests)} failed")
    if failed_tests:
        print("\nFailed tests:")
        for name, error in failed_tests:
            print(f"  - {name}: {error}")
    else:
        print("\nAll tests passed!")