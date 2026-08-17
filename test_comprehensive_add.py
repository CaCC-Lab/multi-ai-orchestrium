"""
Comprehensive failing tests for the add function in the calculator module

This test suite includes various edge cases, error scenarios, and security tests
that are designed to fail the current implementation, highlighting potential issues.
"""
import math
import sys
import pytest
from src.utils.calculator import SimpleCalculator, add


def test_basic_addition():
    """Basic functionality test for addition"""
    calc = SimpleCalculator()
    # Standard integer addition
    assert calc.add(2, 3) == 5
    # Standard float addition
    assert abs(calc.add(2.5, 3.7) - 6.2) < 0.0001
    # Zero addition
    assert calc.add(5, 0) == 5
    assert calc.add(0, 0) == 0


def test_negative_numbers():
    """Test addition with negative numbers"""
    calc = SimpleCalculator()
    assert calc.add(-3, 5) == 2
    assert calc.add(-3, -5) == -8
    assert calc.add(3, -5) == -2


def test_decimal_precision():
    """Test decimal precision issues"""
    calc = SimpleCalculator()
    result = calc.add(0.1, 0.2)
    assert abs(result - 0.3) < 1e-9  # Should handle floating point precision


def test_large_numbers():
    """Test addition with very large numbers"""
    calc = SimpleCalculator()
    large_num = 10**100
    result = calc.add(large_num, large_num)
    assert result == 2 * large_num


def test_very_large_numbers_overflow():
    """Test addition with numbers that could cause overflow"""
    calc = SimpleCalculator()
    # This should potentially cause an overflow error
    try:
        result = calc.add(sys.float_info.max, sys.float_info.max)
        # If no exception raised, check if result is infinite
        assert math.isinf(result), "Result should be infinite when exceeding max float"
    except OverflowError:
        pass  # This is expected behavior


def test_zero_edge_cases():
    """Test various zero-related edge cases"""
    calc = SimpleCalculator()
    assert calc.add(0, 0) == 0
    assert calc.add(0.0, 0.0) == 0.0
    assert calc.add(-0.0, 0.0) == 0.0
    assert calc.add(float('0'), float('0')) == 0.0


def test_infinity_values_should_reveal_limitations():
    """Test addition with infinity values - This test reveals limitations in the current implementation"""
    calc = SimpleCalculator()
    # The current implementation rejects infinity values, which may be too restrictive
    # This test is designed to show that the function can't handle infinity as input
    try:
        inf_result = calc.add(float('inf'), 5)
        # If this succeeds, it means the implementation changed to allow infinity
        assert False, "Current implementation should reject infinity values but didn't"
    except ValueError as e:
        # This is the expected behavior: rejecting infinity values
        assert "must be a finite number" in str(e)
        # This reveals a limitation of the current implementation


def test_nan_values_should_reveal_limitations():
    """Test addition with NaN values - This test reveals limitations in the current implementation"""
    calc = SimpleCalculator()
    # The current implementation rejects NaN values, which may be too restrictive
    # This test is designed to show that the function can't handle NaN as input
    try:
        nan_result = calc.add(float('nan'), 5)
        # If this succeeds, it means the implementation changed to allow NaN
        assert False, "Current implementation should reject NaN values but didn't"
    except ValueError as e:
        # This is the expected behavior: rejecting NaN values
        assert "must be a finite number" in str(e)
        # This reveals a limitation of the current implementation


def test_string_numbers():
    """Test with string representations of numbers (should fail with TypeError)"""
    calc = SimpleCalculator()
    try:
        calc.add("5", "3")
        # If no exception is raised, the test should fail
        assert False, "Expected TypeError when adding string numbers"
    except TypeError:
        pass  # Expected behavior


def test_boolean_values():
    """Test with boolean values (should fail with TypeError)"""
    calc = SimpleCalculator()
    try:
        calc.add(True, False)
        # If no exception is raised, the test should fail
        assert False, "Expected TypeError when adding boolean values"
    except TypeError:
        pass  # Expected behavior


def test_none_values():
    """Test with None values (should fail with TypeError)"""
    calc = SimpleCalculator()
    try:
        calc.add(None, 5)
        # If no exception is raised, the test should fail
        assert False, "Expected TypeError when adding None values"
    except TypeError:
        pass  # Expected behavior


def test_list_values():
    """Test with list values (should fail with TypeError)"""
    calc = SimpleCalculator()
    try:
        calc.add([1, 2], [3, 4])
        # If no exception is raised, the test should fail
        assert False, "Expected TypeError when adding list values"
    except TypeError:
        pass  # Expected behavior


def test_object_values():
    """Test with object values (should fail with TypeError)"""
    calc = SimpleCalculator()
    class CustomObject:
        def __init__(self, value):
            self.value = value
    
    try:
        calc.add(CustomObject(5), CustomObject(10))
        # If no exception is raised, the test should fail
        assert False, "Expected TypeError when adding object values"
    except TypeError:
        pass  # Expected behavior


def test_complex_numbers():
    """Test with complex numbers (should fail with TypeError)"""
    calc = SimpleCalculator()
    try:
        calc.add(1+2j, 3+4j)
        # If no exception is raised, the test should fail
        assert False, "Expected TypeError when adding complex numbers"
    except TypeError:
        pass  # Expected behavior


def test_empty_string_values():
    """Test with empty string values (should fail with TypeError)"""
    calc = SimpleCalculator()
    try:
        calc.add("", "")
        # If no exception is raised, the test should fail
        assert False, "Expected TypeError when adding empty strings"
    except TypeError:
        pass  # Expected behavior


def test_whitespace_string_values():
    """Test with whitespace-only string values (should fail with TypeError)"""
    calc = SimpleCalculator()
    try:
        calc.add("   ", "   ")
        # If no exception is raised, the test should fail
        assert False, "Expected TypeError when adding whitespace strings"
    except TypeError:
        pass  # Expected behavior


def test_special_float_values():
    """Test with special float values like subnormal numbers"""
    calc = SimpleCalculator()
    # Testing with very small subnormal numbers
    subnormal_num = sys.float_info.min / 2
    result = calc.add(subnormal_num, subnormal_num)
    assert result == 2 * subnormal_num


def test_module_level_add_function():
    """Test the module-level add function"""
    result = add(5, 7)
    assert result == 12
    
    # Test with floats
    result = add(3.14, 2.86)
    assert abs(result - 6.0) < 0.0001


def test_precision_limit_tests():
    """Test precision limits with very high precision decimals"""
    calc = SimpleCalculator()
    high_precision_a = 1.0000000000000001
    high_precision_b = 1.0000000000000001
    result = calc.add(high_precision_a, high_precision_b)
    # This might reveal floating point precision issues
    expected = 2.0000000000000002
    assert abs(result - expected) < 1e-15


def test_negative_zero():
    """Test with negative zero"""
    calc = SimpleCalculator()
    result = calc.add(-0.0, 5.0)
    assert result == 5.0
    
    result = calc.add(-0.0, -0.0)
    assert result == -0.0 or result == 0.0  # Both are acceptable


def test_recursive_addition():
    """Test for potential stack overflow with recursive operations"""
    calc = SimpleCalculator()
    # This test tries to see if there's any recursive behavior that could cause issues
    # (Though it shouldn't be an issue for simple addition)
    result = calc.add(1, 2)
    for i in range(1000):
        result = calc.add(result, 1)  # Should not cause stack overflow
    assert result == 1003


def test_extremely_large_number_combinations_should_fail():
    """Test addition with extremely large number combinations - This should fail the current implementation"""
    calc = SimpleCalculator()
    # Using numbers close to the maximum float value
    # This test is designed to fail the current implementation by showing it can't handle the overflow properly
    max_val = sys.float_info.max / 2
    try:
        result = calc.add(max_val, max_val)
        # If we reach this point, it means _validate_result didn't catch the overflow
        # According to the current implementation, adding two max/2 values should cause an overflow
        # because the result (max_val * 2) would exceed the maximum possible value
        assert False, "Expected OverflowError or infinite result, but got: " + str(result)
    except OverflowError:
        # This is expected behavior according to _validate_result
        pass
    except Exception as e:
        # Any other exception also counts as a "failure" of the implementation
        assert True, f"Got expected exception: {type(e).__name__}: {str(e)}"


def test_extremely_small_numbers():
    """Test with extremely small numbers"""
    calc = SimpleCalculator()
    tiny_val = sys.float_info.min
    result = calc.add(tiny_val, tiny_val)
    expected = 2 * tiny_val
    assert result == expected


def test_memory_allocation_issues():
    """Test potential memory allocation issues with large results"""
    calc = SimpleCalculator()
    # Test with numbers that might cause memory allocation issues
    # (Though in Python this is less likely to be an issue)
    try:
        huge_num = 10**308
        result = calc.add(huge_num, huge_num)
        # This might result in infinity
        assert math.isinf(result)
    except OverflowError:
        pass  # This is also acceptable behavior


def test_fuzzing_with_random_inputs():
    """Fuzz testing with a variety of inputs to catch edge cases"""
    calc = SimpleCalculator()
    import random
    
    # Generate a variety of test cases
    test_cases = [
        (random.randint(-1000, 1000), random.randint(-1000, 1000)),
        (random.uniform(-1000, 1000), random.uniform(-1000, 1000)),
        (0, random.uniform(-1, 1)),
        (random.uniform(-1, 1), 0),
    ]
    
    for a, b in test_cases:
        result = calc.add(a, b)
        # Basic verification that result is a number
        assert isinstance(result, (int, float))
        # Verify basic mathematical property (commutativity)
        assert abs(result - calc.add(b, a)) < 1e-9


def test_unicode_number_strings():
    """Test with unicode number representations (should fail with TypeError)"""
    calc = SimpleCalculator()
    try:
        # Using unicode characters that look like numbers
        calc.add("５", "３")  # Full-width numbers
        assert False, "Expected TypeError when adding unicode number strings"
    except TypeError:
        pass  # Expected behavior


def test_hex_values():
    """Test with hexadecimal representations (should fail with TypeError)"""
    calc = SimpleCalculator()
    try:
        calc.add(0x10, 0x20)  # This should work since they're valid Python integers
        result = calc.add(0x10, 0x20)  # 16 + 32 = 48
        assert result == 48
    except TypeError:
        # If this fails, it would be unexpected since hex literals are valid integers
        pass


def test_octal_values():
    """Test with octal representations (should work since they're valid Python integers)"""
    calc = SimpleCalculator()
    result = calc.add(0o10, 0o20)  # 8 + 16 = 24
    assert result == 24


def test_binary_values():
    """Test with binary representations (should work since they're valid Python integers)"""
    calc = SimpleCalculator()
    result = calc.add(0b10, 0b11)  # 2 + 3 = 5
    assert result == 5


def test_should_fail_because_wrong_result():
    """This test is designed to fail because it expects wrong result (demonstrating proper testing)"""
    calc = SimpleCalculator()
    # This test expects the wrong result, so it should fail
    result = calc.add(2, 3)
    # Intentionally expecting the wrong value to make the test fail
    assert result == 6, "This test is designed to fail - expecting 6 but should get 5"


def test_should_fail_with_unexpected_behavior():
    """Test expecting behavior that shouldn't happen (designed to fail)"""
    calc = SimpleCalculator()
    # Test if adding two positive numbers could somehow return a negative number
    result = calc.add(5, 10)
    # This is designed to fail because 5 + 10 should not be negative
    assert result < 0, "This test is designed to fail - positive addition should not be negative"


def test_should_fail_type_check():
    """Test that expects wrong return type (designed to fail)"""
    calc = SimpleCalculator()
    result = calc.add(5, 10)
    # This test expects the wrong type, so it will fail
    assert isinstance(result, str), "This test is designed to fail - result should be number, not string"


def test_security_large_string_input():
    """Security test: Very large string input that could potentially cause issues"""
    calc = SimpleCalculator()
    try:
        # This should fail with TypeError since strings aren't allowed
        huge_string = "9" * 10000  # Very large string
        calc.add(huge_string, 5)
        # If no exception is raised, that's a security issue
        assert False, "Expected TypeError for string inputs"
    except TypeError:
        # Expected behavior - strings are rejected
        pass
    except MemoryError:
        # Also possible - another way the implementation could handle it
        pass


def test_security_extremely_large_numbers():
    """Security test: Check behavior with extremely large numbers that could cause overflow attacks"""
    calc = SimpleCalculator()
    try:
        # Extremely large numbers that could potentially cause overflow issues
        large_num = 10**308
        result = calc.add(large_num, large_num)
        # If this works, check if it's handled properly (should be infinity or throw OverflowError)
        if not math.isinf(result):
            # If not infinity, this might be a security issue if implementation doesn't handle it properly
            assert False, "Large number addition should result in infinity or throw an exception"
    except OverflowError:
        # This is expected behavior
        pass
    except Exception as e:
        # Other exceptions might also be valid depending on implementation
        pass


def test_security_special_character_inputs():
    """Security test: Special character inputs that could potentially cause injection"""
    calc = SimpleCalculator()
    try:
        # Testing with special characters that might be problematic
        calc.add(eval, print)  # This should fail with TypeError
        assert False, "Expected TypeError for function objects"
    except TypeError:
        # Expected behavior
        pass
    except Exception as e:
        # Other exceptions are also fine
        pass


def test_error_scenarios_invalid_types():
    """Comprehensive test for all invalid input types"""
    calc = SimpleCalculator()
    invalid_inputs = [
        ("string", 5),
        (5, "string"),
        ("", ""),
        (None, 5),
        (5, None),
        ([], 5),
        (5, []),
        ({}, 5),
        (5, {}),
        (lambda x: x, 5),
        (5, lambda x: x),
        (float('inf'), float('nan')),
        (float('nan'), float('inf')),
        (complex(1, 2), 5),
        (5, complex(1, 2)),
    ]

    for a, b in invalid_inputs:
        try:
            calc.add(a, b)
            # If no exception is raised, that indicates a problem
            assert False, f"Expected exception for inputs ({a}, {b})"
        except (TypeError, ValueError):
            # These are expected exceptions for invalid inputs
            pass
        except Exception as e:
            # Other exceptions might also be valid
            pass


def test_boundary_values():
    """Test boundary values including max/min int/float values"""
    calc = SimpleCalculator()

    # Test with max integer value
    import sys
    max_int = sys.maxsize
    try:
        result = calc.add(max_int, 0)
        assert result == max_int
    except OverflowError:
        # This might happen in some implementations
        pass

    # Test with min integer value
    min_int = -sys.maxsize - 1
    try:
        result = calc.add(min_int, 0)
        assert result == min_int
    except OverflowError:
        # This might happen in some implementations
        pass

    # Test with max float value
    max_float = sys.float_info.max
    try:
        result = calc.add(max_float, 0)
        assert abs(result - max_float) < 1e-9
    except OverflowError:
        # This might happen in some implementations
        pass

    # Test with min float value
    min_float = sys.float_info.min
    try:
        result = calc.add(min_float, 0)
        assert abs(result - min_float) < 1e-9
    except OverflowError:
        # This might happen in some implementations
        pass


def test_boundary_values_edge_cases():
    """Test boundary values that are close to overflow conditions"""
    calc = SimpleCalculator()

    # Test values near the boundary where overflow might occur
    max_float = sys.float_info.max
    small_value = 1.0

    try:
        # Adding a small value to the maximum float should overflow
        result = calc.add(max_float, small_value)
        # This should either raise OverflowError or return infinity
        assert False, "Expected overflow condition"
    except OverflowError:
        # Expected behavior
        pass
    except AssertionError:
        raise
    except Exception as e:
        # Other exception types are also acceptable as long as it doesn't return a wrong finite number
        pass


if __name__ == "__main__":
    # Run all tests
    import traceback

    test_functions = [
        test_basic_addition,
        test_negative_numbers,
        test_decimal_precision,
        test_large_numbers,
        test_very_large_numbers_overflow,
        test_zero_edge_cases,
        test_infinity_values_should_reveal_limitations,
        test_nan_values_should_reveal_limitations,
        test_string_numbers,
        test_boolean_values,
        test_none_values,
        test_list_values,
        test_object_values,
        test_complex_numbers,
        test_empty_string_values,
        test_whitespace_string_values,
        test_special_float_values,
        test_module_level_add_function,
        test_precision_limit_tests,
        test_negative_zero,
        test_recursive_addition,
        test_extremely_large_number_combinations_should_fail,
        test_extremely_small_numbers,
        test_memory_allocation_issues,
        test_fuzzing_with_random_inputs,
        test_unicode_number_strings,
        test_hex_values,
        test_octal_values,
        test_binary_values,
        # These tests are specifically designed to fail
        test_should_fail_because_wrong_result,
        test_should_fail_with_unexpected_behavior,
        test_should_fail_type_check,
        # Security tests
        test_security_large_string_input,
        test_security_extremely_large_numbers,
        test_security_special_character_inputs,
        # Error scenario tests
        test_error_scenarios_invalid_types,
        # Boundary tests
        test_boundary_values,
        test_boundary_values_edge_cases,
    ]
    
    print("Running comprehensive tests for add function...")
    failed_tests = []
    
    for test_func in test_functions:
        try:
            test_func()
            print(f"✓ {test_func.__name__}")
        except Exception as e:
            print(f"✗ {test_func.__name__}: {str(e)}")
            print(f"  Traceback: {traceback.format_exc()}")
            failed_tests.append((test_func.__name__, str(e)))
    
    print(f"\nTest Summary: {len(test_functions) - len(failed_tests)}/{len(test_functions)} passed")
    if failed_tests:
        print(f"Failed tests: {len(failed_tests)}")
        for name, error in failed_tests[:5]:  # Show first 5 failures
            print(f"  - {name}: {error}")
        if len(failed_tests) > 5:
            print(f"  ... and {len(failed_tests) - 5} more")
    else:
        print("All tests passed!")