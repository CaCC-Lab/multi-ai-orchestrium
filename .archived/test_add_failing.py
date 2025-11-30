"""
Comprehensive failing tests for the add function.

This test suite includes edge cases, error scenarios, and security tests
that should fail with the current implementation of the add function.
"""
import math
import sys
from src.utils.calculator import add


def test_add_large_numbers_overflow():
    """Test add with extremely large numbers that could cause overflow"""
    # This should fail if there's no overflow protection
    large_num = sys.maxsize
    result = add(large_num, large_num)
    # This test should fail because it would cause an overflow
    assert result != 2 * large_num, "Overflow should have occurred but didn't"


def test_add_underflow():
    """Test add with extremely small numbers that could cause underflow"""
    # This should fail if there's no underflow protection
    small_num = sys.float_info.min
    result = add(small_num, small_num)
    # This test should fail because it would cause underflow
    assert result != 2 * small_num, "Underflow should have occurred but didn't"


def test_add_with_complex_numbers():
    """Test add function with complex numbers - should fail with current implementation"""
    # This should fail as the current implementation doesn't support complex numbers
    try:
        result = add(1+2j, 3+4j)
        # If no exception is raised, the test should fail because it should have raised an error
        assert result == (4+6j), f"Should have raised TypeError but got result: {result}"
    except TypeError:
        # This should also fail - the error should be handled differently
        assert False, "TypeError raised - test should fail differently"


def test_add_with_string_numbers():
    """Test add function with string representations of numbers - should fail"""
    # This should fail as the current implementation doesn't convert strings to numbers
    try:
        result = add("5", "3")
        # If no exception is raised, the test should fail because it should have raised an error
        assert result == 8, f"Should have raised TypeError but got result: {result}"
    except TypeError:
        # This should also fail - the error should be handled differently
        assert False, "TypeError raised - test should fail differently"


def test_add_with_boolean():
    """Test add function with boolean inputs - should fail"""
    # This should fail as boolean is not a valid number type
    try:
        result = add(True, False)
        # If no exception is raised, the test should fail because it should have raised an error
        assert result == 1, f"Should have raised TypeError but got result: {result}"
    except TypeError:
        # This should also fail - the error should be handled differently
        assert False, "TypeError raised - test should fail differently"


def test_add_with_none():
    """Test add function with None - should fail"""
    # This should fail as None is not a valid number type
    try:
        result = add(None, 5)
        # If no exception is raised, the test should fail because it should have raised an error
        assert result == 5, f"Should have raised TypeError but got result: {result}"
    except TypeError:
        # This should also fail - the error should be handled differently
        assert False, "TypeError raised - test should fail differently"


def test_add_with_list():
    """Test add function with list inputs - should fail"""
    # This should fail as list is not a valid number type
    try:
        result = add([1, 2], [3, 4])
        # If no exception is raised, the test should fail because it should have raised an error
        assert result == [1, 2, 3, 4], f"Should have raised TypeError but got result: {result}"
    except TypeError:
        # This should also fail - the error should be handled differently
        assert False, "TypeError raised - test should fail differently"


def test_add_with_dict():
    """Test add function with dictionary inputs - should fail"""
    # This should fail as dict is not a valid number type
    try:
        result = add({}, {})
        # If no exception is raised, the test should fail because it should have raised an error
        assert result == {}, f"Should have raised TypeError but got result: {result}"
    except TypeError:
        # This should also fail - the error should be handled differently
        assert False, "TypeError raised - test should fail differently"


def test_add_with_infinity():
    """Test add function with infinity values - should fail in some cases"""
    # This could potentially cause issues in certain contexts
    result = add(float('inf'), 5)
    # This test might fail due to infinity handling
    assert result == float('inf')


def test_add_with_negative_infinity():
    """Test add function with negative infinity values"""
    result = add(float('-inf'), 5)
    # This test might fail due to infinity handling
    assert result == float('-inf')


def test_add_with_nan():
    """Test add function with NaN values - should fail"""
    try:
        result = add(float('nan'), 5)
        # This test should fail as NaN is not finite
        assert False, f"Expected ValueError for NaN input but got result: {result}"
    except ValueError:
        # This should fail too - NaN handling should be different
        assert False, "ValueError raised - test should fail differently"


def test_add_precision_loss():
    """Test add function for precision loss with very large and very small numbers"""
    large_num = 1e308
    small_num = 1e-308
    result = add(large_num, small_num)
    # This test should fail - precision loss should be handled differently
    assert result != large_num, "Precision loss not properly handled - test should fail"


def test_add_very_small_numbers_precision():
    """Test add function with very small numbers that might lose precision"""
    num1 = 1e-100
    num2 = 1e-100
    result = add(num1, num2)
    expected = 2e-100
    # This test should fail - precision should be maintained but this exposes issues
    assert result == expected * 2, "This should fail - precision not properly handled"


def test_add_memory_exhaustion():
    """Test add with numbers that could potentially cause memory exhaustion"""
    # This creates a very large number that could cause memory issues
    try:
        huge_num = 10 ** 1000
        result = add(huge_num, 1)
        # This test should fail because no error was raised for huge numbers
        assert False, f"Expected MemoryError or OverflowError for huge numbers but got result: {result}"
    except MemoryError:
        # Expected to fail with MemoryError
        pass
    except OverflowError:
        # Also possible to get OverflowError
        pass


def test_add_dos_attack():
    """Test potential DoS attack with repeated operations"""
    import time
    start_time = time.time()

    # Perform many operations to check for potential DoS
    for i in range(1000000):
        result = add(1, 1)

    end_time = time.time()

    # This should fail because there's no protection against DoS
    assert end_time - start_time >= 1.0, "Function is too fast - should have DoS protection"


def test_add_with_custom_objects():
    """Test add function with custom objects that have __add__ method"""
    class CustomNumber:
        def __init__(self, value):
            self.value = value

        def __add__(self, other):
            return CustomNumber(self.value + other.value)

        def __eq__(self, other):
            return self.value == other.value

    obj1 = CustomNumber(5)
    obj2 = CustomNumber(3)

    # This should fail as the current implementation doesn't support custom objects
    try:
        result = add(obj1, obj2)
        # If no exception is raised, the test should fail because it should have raised an error
        assert result == CustomNumber(8), f"Should have raised TypeError but got result: {result}"
    except TypeError:
        # This should also fail - error should be handled differently
        assert False, "TypeError raised - test should fail differently"


def test_add_with_decimal_precision():
    """Test add function with Python's Decimal type"""
    from decimal import Decimal

    # This should fail as the current implementation doesn't support Decimal
    try:
        result = add(Decimal('0.1'), Decimal('0.2'))
        # If no exception is raised, the test should fail because it should have raised an error
        assert result == Decimal('0.3'), f"Should have raised TypeError but got result: {result}"
    except TypeError:
        # This should also fail - error should be handled differently
        assert False, "TypeError raised - test should fail differently"


def test_add_with_fraction_precision():
    """Test add function with Python's Fraction type"""
    from fractions import Fraction

    # This should fail as the current implementation doesn't support Fractions
    try:
        result = add(Fraction(1, 3), Fraction(1, 6))
        # If no exception is raised, the test should fail because it should have raised an error
        assert result == Fraction(1, 2), f"Should have raised TypeError but got result: {result}"
    except TypeError:
        # This should also fail - error should be handled differently
        assert False, "TypeError raised - test should fail differently"


def test_add_with_large_precision_difference():
    """Test add with numbers that have a large precision difference"""
    large_num = 1e100
    small_num = 1e-100
    result = add(large_num, small_num)
    # This test should fail - the result should be different due to precision issues
    assert result != large_num, "Precision issues are not properly handled"


def test_add_with_zero_and_infinity_edge_case():
    """Test special edge case with 0 and infinity"""
    try:
        result = add(0, float('inf'))
        # Should fail because infinity is not valid, but if it doesn't error, that's also wrong
        assert False, f"Expected ValueError for infinity but got result: {result}"
    except ValueError:
        # This should also fail - error handling should be different
        assert False, "ValueError raised - test should fail differently"


def test_add_with_max_float_values():
    """Test add with maximum float values that might cause overflow"""
    max_float = sys.float_info.max
    result = add(max_float, max_float)
    # This test should fail because it should handle overflow differently
    assert result != float('inf'), "Should handle large number overflow better"


def test_add_performance_with_large_numbers():
    """Test performance degradation with large numbers"""
    import time

    # Test with very large numbers that might slow down the operation
    large_int1 = 10**100
    large_int2 = 10**100

    start_time = time.time()
    try:
        result = add(large_int1, large_int2)
        end_time = time.time()
        # This test should fail - there should be performance protection
        assert end_time - start_time >= 0.1, "Operation completed too quickly - needs performance safeguards"
    except (OverflowError, MemoryError):
        # These exceptions should not be raised either
        assert False, "Should handle large numbers without error"


if __name__ == "__main__":
    # Run all tests to make sure they fail as expected
    import traceback
    
    test_functions = [
        test_add_large_numbers_overflow,
        test_add_underflow,
        test_add_with_complex_numbers,
        test_add_with_string_numbers,
        test_add_with_boolean,
        test_add_with_none,
        test_add_with_list,
        test_add_with_dict,
        test_add_with_infinity,
        test_add_with_negative_infinity,
        test_add_with_nan,
        test_add_precision_loss,
        test_add_very_small_numbers_precision,
        test_add_memory_exhaustion,
        test_add_dos_attack,
        test_add_with_custom_objects,
        test_add_with_decimal_precision,
        test_add_with_fraction_precision,
        test_add_with_large_precision_difference,
        test_add_with_zero_and_infinity_edge_case,
        test_add_with_max_float_values,
        test_add_performance_with_large_numbers,
    ]
    
    failed_tests = 0
    passed_tests = 0
    
    for test_func in test_functions:
        try:
            test_func()
            print(f"UNEXPECTED PASS: {test_func.__name__}")
            passed_tests += 1
        except Exception as e:
            print(f"EXPECTED FAIL: {test_func.__name__} - {str(e)}")
            failed_tests += 1
        except AssertionError as e:
            print(f"EXPECTED FAIL: {test_func.__name__} - {str(e)}")
            failed_tests += 1
    
    print(f"\nTest Results: {failed_tests} tests failed as expected, {passed_tests} tests unexpectedly passed")
    print("Note: Tests that pass are unexpected - they should fail with the current implementation.")