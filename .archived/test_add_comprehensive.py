"""
Comprehensive tests for the add function that should initially fail.

These tests cover edge cases, error scenarios, and potential security issues
that may not be handled properly in the current implementation.
"""
import math
import sys
import pytest
from src.utils.calculator import add


def test_add_with_none_values():
    """Test adding with None values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(None, 5)
    with pytest.raises(TypeError):
        add(5, None)
    with pytest.raises(TypeError):
        add(None, None)


def test_add_with_string_values():
    """Test adding with string values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add("5", 3)
    with pytest.raises(TypeError):
        add(5, "3")
    with pytest.raises(TypeError):
        add("5", "3")


def test_add_with_boolean_values():
    """Test adding with boolean values - should fail with TypeError"""
    # Booleans should be handled specially since in Python, isinstance(True, int) is True
    with pytest.raises(TypeError):
        add(True, 5)
    with pytest.raises(TypeError):
        add(5, False)
    with pytest.raises(TypeError):
        add(True, False)


def test_add_with_list_values():
    """Test adding with list values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add([1, 2], 5)
    with pytest.raises(TypeError):
        add(5, [3, 4])
    with pytest.raises(TypeError):
        add([1, 2], [3, 4])


def test_add_with_dict_values():
    """Test adding with dict values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add({"a": 1}, 5)
    with pytest.raises(TypeError):
        add(5, {"b": 2})
    with pytest.raises(TypeError):
        add({"a": 1}, {"b": 2})


def test_add_with_complex_values():
    """Test adding with complex values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(1+2j, 5)
    with pytest.raises(TypeError):
        add(5, 1+2j)
    with pytest.raises(TypeError):
        add(1+2j, 3+4j)


def test_add_with_nan_values():
    """Test adding with NaN values - should fail with ValueError"""
    with pytest.raises(ValueError):
        add(float('nan'), 5)
    with pytest.raises(ValueError):
        add(5, float('nan'))
    with pytest.raises(ValueError):
        add(float('nan'), float('nan'))


def test_add_with_infinity_values():
    """Test adding with infinity values - should fail with ValueError"""
    with pytest.raises(ValueError):
        add(float('inf'), 5)
    with pytest.raises(ValueError):
        add(5, float('inf'))
    with pytest.raises(ValueError):
        add(float('-inf'), 5)
    with pytest.raises(ValueError):
        add(5, float('-inf'))
    # This test is designed to fail if the function allows infinity operations
    with pytest.raises(ValueError):
        add(float('inf'), float('inf'))
    with pytest.raises(ValueError):
        add(float('-inf'), float('-inf'))
    with pytest.raises(ValueError):
        add(float('inf'), float('-inf'))


def test_add_large_numbers_overflow():
    """Test adding very large numbers that might cause overflow"""
    large_num = sys.float_info.max
    # This should fail as it would result in infinity
    result = add(large_num, large_num)
    assert math.isinf(result)  # This should cause an issue


def test_add_precision_precision_loss():
    """Test floating point precision issues - the function should handle these properly but might not"""
    # These values should demonstrate precision loss if not handled properly
    result = add(0.1, 0.2)
    # The implementation uses Decimal, so this should pass, but let's test precision at the limits
    expected = 0.3
    assert result == expected  # This should work with the Decimal implementation


def test_add_negative_zero():
    """Test adding with negative zero values"""
    result = add(-0.0, 5.0)
    expected = 5.0
    assert result == expected
    
    result2 = add(5.0, -0.0)
    assert result2 == 5.0
    
    result3 = add(-0.0, -0.0)
    assert result3 == -0.0


def test_add_underflow_values():
    """Test adding very small numbers that could underflow"""
    tiny_num = sys.float_info.min
    result = add(tiny_num, tiny_num)
    assert result == tiny_num * 2  # Should work but might have precision issues


def test_add_mixed_types_int_float():
    """Test adding mixed int and float types"""
    result = add(5, 3.5)
    expected = 8.5
    assert result == expected


def test_add_with_custom_objects():
    """Test adding with custom objects that might have __add__ defined"""
    class CustomNumber:
        def __init__(self, value):
            self.value = value
            
    obj1 = CustomNumber(5)
    obj2 = CustomNumber(3)
    with pytest.raises(TypeError):
        add(obj1, obj2)


def test_add_extremely_large_numbers():
    """Test with numbers that are extremely large (beyond normal float range)"""
    # The current implementation should convert very large numbers to inf, which would raise ValueError
    # This test will expose if the implementation doesn't properly handle the validation after conversion
    large_int = 10**308  # This is at the edge of float range
    # Actually this might not raise an error if it's within range but let's check if adding two large numbers
    # leads to overflow situation
    with pytest.raises((ValueError, OverflowError)):
        # This is a test that might fail the implementation if it doesn't handle large number addition properly
        result = add(large_int, large_int)
        # If it returns inf without raising ValueError, that's a potential issue
        assert math.isinf(result)  # This assertion should expose the issue if values become infinite


def test_add_extremely_small_numbers():
    """Test with numbers that are extremely close to 0"""
    import sys
    # Check for denormalized numbers handling
    small_num = sys.float_info.min / 10  # Very small number
    result = add(small_num, small_num)
    # The precision might be lost when adding very small numbers
    expected = small_num * 2
    # This test is designed to fail if there are underlying issues with very small number handling
    # For example, if underflow occurs when it shouldn't
    assert result == expected and result != 0.0, "Very small number addition caused underflow or precision loss"


def test_add_with_decimal_precision_limits():
    """Test adding numbers that could exceed Decimal precision limits"""
    # Test potential precision manipulation through Decimal context
    import decimal

    # Set a very low precision to see if it affects the function
    old_context = decimal.getcontext().prec
    try:
        decimal.setcontext(decimal.Context(prec=1))
        result = add(1.999999, 2.999999)
        # This might cause unexpected behavior if precision isn't handled properly
        # The function should restore its own precision, but there might be issues
        assert result not in [5.0, 4.999998], "Decimal precision manipulation affected result incorrectly"
    finally:
        # Restore original precision
        decimal.setcontext(decimal.Context(prec=old_context))


def test_add_timing_attack_potential():
    """Test if the function takes different time for different input sizes (potential timing attack)"""
    import time

    # Time the function with normal inputs
    start_time = time.time()
    for _ in range(1000):
        add(1.0, 2.0)
    normal_time = time.time() - start_time

    # Time the function with potentially expensive inputs
    start_time = time.time()
    for _ in range(1000):
        add(1e300, 1e300)  # Very large numbers
    large_time = time.time() - start_time

    # If there's a significant difference in timing, it might indicate a potential side-channel vulnerability
    # This test would fail if timing differs significantly
    assert abs(normal_time - large_time) < 0.1, "Significant timing difference detected, potential for timing attacks"


def test_add_recursive_or_circular_objects():
    """Test with potentially recursive or circular references"""
    # Create a mock that could cause problems
    class BadNumber:
        def __str__(self):
            return "bad_value"
        def __repr__(self):
            return self.__str__()

    bad_num = BadNumber()
    # This could potentially cause issues depending on how values are processed internally
    with pytest.raises(TypeError):
        add(bad_num, 5)


def test_add_decimal_context_manipulation():
    """Test if manipulating decimal context externally affects function behavior"""
    import decimal
    from decimal import Decimal, InvalidOperation

    # Change decimal context before calling add
    original_traps = decimal.getcontext().traps[decimal.InvalidOperation]
    decimal.getcontext().traps[decimal.InvalidOperation] = True

    try:
        # This might cause unexpected behavior if the function doesn't use its own context
        result = add(Decimal('1.5'), Decimal('2.5'))
        assert result == 4.0, "Decimal context manipulation caused incorrect behavior"
    except:
        # If it raises an error, that's potentially a vulnerability
        assert False, "Decimal context manipulation caused function to fail"
    finally:
        # Restore original context
        decimal.getcontext().traps[decimal.InvalidOperation] = original_traps


def test_add_performance_degradation():
    """Test if the function has performance degradation with specific inputs"""
    import time

    # Test with inputs that might cause performance issues
    start = time.time()
    for i in range(10000):
        add(1.0/3, 2.0/3)  # Fractional values that don't convert cleanly to binary
    duration = time.time() - start

    # If it takes too long, there might be performance issues
    assert duration < 1.0, "Function shows signs of performance degradation with fractional inputs"


def test_add_floating_point_representation_issues():
    """Test for floating point representation issues that might slip through"""
    # These values commonly cause issues in floating point operations
    result1 = add(0.1, 0.2)
    result2 = add(0.2, 0.1)

    # They should be equal, but floating point precision might cause issues
    assert result1 == result2, "Commutative property failed due to floating point precision"

    # More importantly, check if 0.1 + 0.2 equals 0.3
    expected = 0.3
    assert result1 == expected, f"0.1 + 0.2 = {result1}, expected {expected}, showing floating point precision issues"


def test_add_special_string_representations():
    """Test with strings that represent numbers but aren't numeric types"""
    # These should cause TypeError since they're not actually numbers
    with pytest.raises(TypeError):
        add("1e5", 100)
    with pytest.raises(TypeError):
        add("3.14159", 2.71828)


def test_add_with_bytes_values():
    """Test adding with bytes values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(b"5", 10)
    with pytest.raises(TypeError):
        add(10, b"5")


def test_add_with_unicode_values():
    """Test adding with unicode string values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add("5", 10)
    with pytest.raises(TypeError):
        add(10, "5")


def test_add_with_function_values():
    """Test adding with function values - should fail with TypeError"""
    def func1():
        return 5
    
    def func2():
        return 3
    
    with pytest.raises(TypeError):
        add(func1, 5)
    with pytest.raises(TypeError):
        add(5, func2)
    with pytest.raises(TypeError):
        add(func1, func2)


def test_add_malicious_input():
    """Test with potentially malicious or problematic input"""
    import decimal
    
    # Test with decimal context that could be manipulated
    decimal.setcontext(decimal.Context(prec=1))
    result = add(1.23456789, 2.34567891)
    # This might cause unexpected behavior if precision is manipulated
    
    # Reset to default context
    decimal.setcontext(decimal.DefaultContext)


def test_add_memory_exhaustion():
    """Test with inputs that could potentially cause memory issues"""
    # This test creates large integers that could potentially cause issues
    huge_int = 10**1000
    # This test is designed to fail if the implementation can't handle huge integers properly
    # The function should either raise an exception or handle it correctly
    try:
        result = add(huge_int, huge_int)
        # If it doesn't raise an exception, there might be an issue with how huge numbers are handled
        assert False, "Huge integer addition should have raised an exception or handled properly"
    except (OverflowError, ValueError, MemoryError):
        # This is expected behavior
        pass
    except Exception as e:
        # Any other exception means there's an issue
        assert False, f"Unexpected exception with huge integers: {e}"