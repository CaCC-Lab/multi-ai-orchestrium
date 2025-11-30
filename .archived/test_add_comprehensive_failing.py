"""
Comprehensive Failing Tests for the add function

These tests are designed to expose potential issues, vulnerabilities, and edge cases
in the add function implementation. All tests are expected to fail initially.
"""
import math
import sys
import pytest
import decimal
import gc
import time
from src.utils.calculator import add


def test_add_mixed_types_with_boolean():
    """Test adding with boolean values - should fail with TypeError"""
    # Booleans are technically subclass of int in Python, but the function should reject them
    with pytest.raises(TypeError):
        add(True, 5)
    with pytest.raises(TypeError):
        add(5, False)
    with pytest.raises(TypeError):
        add(True, True)
    with pytest.raises(TypeError):
        add(False, False)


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
    with pytest.raises(TypeError):
        add("", 5)
    with pytest.raises(TypeError):
        add("abc", "def")


def test_add_with_list_tuple_values():
    """Test adding with list/tuple values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add([1, 2], 5)
    with pytest.raises(TypeError):
        add(5, (3, 4))
    with pytest.raises(TypeError):
        add([1, 2], [3, 4])
    with pytest.raises(TypeError):
        add((1, 2), (3, 4))


def test_add_with_dict_set_values():
    """Test adding with dict/set values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add({"a": 1}, 5)
    with pytest.raises(TypeError):
        add(5, {"b": 2})
    with pytest.raises(TypeError):
        add({"a": 1}, {"b": 2})
    with pytest.raises(TypeError):
        add({1, 2}, {3, 4})


def test_add_with_complex_values():
    """Test adding with complex numbers - should fail with TypeError"""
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
    with pytest.raises(ValueError):
        add(float('inf'), float('inf'))
    with pytest.raises(ValueError):
        add(float('-inf'), float('-inf'))
    with pytest.raises(ValueError):
        add(float('inf'), float('-inf'))


def test_add_with_very_large_numbers_overflow():
    """Test adding with numbers that cause overflow"""
    # The addition of these large numbers should result in infinity, 
    # which should trigger a ValueError based on the validation
    large_num = sys.float_info.max / 2  # Half of max to avoid immediate overflow
    result = add(large_num, large_num)
    # This should fail because the result will be infinity
    assert not math.isinf(result), "Result should not be infinite"


def test_add_with_very_small_numbers_underflow():
    """Test adding with numbers that could cause underflow"""
    # Test with very small positive numbers
    tiny_num = sys.float_info.min
    result = add(tiny_num, tiny_num)
    # Check if underflow occurred
    expected = tiny_num * 2
    assert result == expected, "Underflow occurred during addition"


def test_add_precision_with_decimal_limits():
    """Test decimal precision limits"""
    # Test precision with many decimal places
    precise_num1 = 0.123456789012345678901234567890
    precise_num2 = 0.987654321098765432109876543210
    result = add(precise_num1, precise_num2)
    expected = 1.111111110111111111011111111100
    # This might fail due to precision issues
    assert result == expected, f"Precision lost: got {result}, expected {expected}"


def test_add_floating_point_precision_errors():
    """Test for classic floating point precision errors"""
    result = add(0.1, 0.2)
    expected = 0.3
    # This should fail due to floating point precision issues if not handled properly
    assert result == expected, f"Expected {expected}, got {result}"


def test_add_negative_zero_handling():
    """Test handling of negative zero"""
    result = add(-0.0, 0.0)
    expected = 0.0
    # Check that -0.0 + 0.0 = 0.0
    assert result == expected, f"Negative zero handling failed: got {result}"
    
    result2 = add(-0.0, 5.0)
    expected2 = 5.0
    assert result2 == expected2, f"Negative zero with positive failed: got {result2}"


def test_add_very_large_and_very_small_numbers():
    """Test adding very large and very small numbers (catastrophic cancellation)"""
    large_num = 1e200
    small_num = 1e-200
    result = add(large_num, small_num)
    # The small number might get lost in precision
    assert result == large_num, "Small number precision was lost in addition"


def test_add_with_custom_numeric_objects():
    """Test with custom objects that mimic numbers"""
    class FakeNumber:
        def __init__(self, value):
            self.value = value

        def __str__(self):
            return str(self.value)

        def __repr__(self):
            return str(self.value)

    fake_num1 = FakeNumber(5)
    fake_num2 = FakeNumber(10)
    
    with pytest.raises(TypeError):
        add(fake_num1, fake_num2)


def test_add_with_mock_objects():
    """Test with mock objects that have numeric methods"""
    from unittest.mock import Mock
    mock1 = Mock()
    mock1.__str__ = Mock(return_value="5")
    mock2 = Mock()
    mock2.__str__ = Mock(return_value="10")
    
    with pytest.raises(TypeError):
        add(mock1, mock2)


def test_add_memory_usage_large_numbers():
    """Test memory usage with extremely large numbers"""
    # Create a very large integer
    huge_num = 10 ** 10000
    # This might cause memory issues or improper handling
    result = add(huge_num, huge_num)
    # The result should be twice the huge number
    expected = huge_num * 2
    assert result == expected, "Memory handling issue with huge integers"


def test_add_performance_with_extreme_values():
    """Test performance with extreme values"""
    import time
    
    # Test performance with normal values
    start_time = time.time()
    for i in range(10000):
        result = add(1.0, 2.0)
    normal_time = time.time() - start_time
    
    # Test performance with extreme values
    start_time = time.time()
    for i in range(10000):
        add(1e308, 1e308)  # Near the float limit
    extreme_time = time.time() - start_time
    
    # The extreme test should not take significantly longer
    # If it does, there might be performance issues
    assert extreme_time / normal_time < 10, "Performance degradation with extreme values"


def test_add_timing_side_channel():
    """Test for timing side-channel vulnerabilities"""
    import time
    import statistics
    
    # Time the function with various inputs
    times = []
    inputs = [
        (1, 2),  # Small integers
        (1.1, 2.2),  # Small floats
        (1e100, 1e100),  # Large numbers
        (-1e100, -1e100),  # Negative large numbers
    ]
    
    for a, b in inputs * 1000:  # Repeat to get better timing
        start = time.time()
        add(a, b)
        times.append(time.time() - start)
    
    # Calculate standard deviation of execution times
    std_dev = statistics.stdev(times)
    mean_time = statistics.mean(times)
    
    # If standard deviation is high relative to mean, there might be timing variations
    if mean_time > 0:
        relative_std_dev = std_dev / mean_time
        assert relative_std_dev < 0.5, f"High timing variance detected: {relative_std_dev}"


def test_add_with_special_decimal_context():
    """Test behavior when decimal context is manipulated"""
    # Save original context
    original_context = decimal.getcontext().copy()
    
    try:
        # Manipulate the decimal context
        decimal.setcontext(decimal.Context(
            prec=3,  # Very low precision
            rounding=decimal.ROUND_DOWN,
            traps=[decimal.Inexact]
        ))
        
        # This should still work correctly regardless of global context
        result = add(1.23456789, 2.34567891)
        expected = 3.58024680  # Approximate
        # This might fail if the function doesn't use its own decimal context
        assert abs(result - expected) < 0.001, f"Decimal context affected result: {result}"
    finally:
        # Restore original context
        decimal.setcontext(original_context)


def test_add_decimal_context_leakage():
    """Test for decimal context modifications that leak to caller"""
    # Check initial context precision
    initial_prec = decimal.getcontext().prec
    
    # Call add function
    add(1.5, 2.5)
    
    # Check if the precision changed
    final_prec = decimal.getcontext().prec
    assert initial_prec == final_prec, f"Decimal context leaked: {initial_prec} -> {final_prec}"


def test_add_with_byte_values():
    """Test with byte values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(b"5", 5)
    with pytest.raises(TypeError):
        add(5, b"5")
    with pytest.raises(TypeError):
        add(b"5", b"10")


def test_add_with_bytearray_values():
    """Test with bytearray values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(bytearray(b"5"), 5)
    with pytest.raises(TypeError):
        add(5, bytearray(b"5"))


def test_add_repeated_calls_memory_leak():
    """Test for memory leaks with repeated calls"""
    initial_objects = len(gc.get_objects())
    
    # Make many calls to add
    for i in range(100000):
        result = add(1.0, 2.0)
        # Don't store result to avoid influencing garbage collection
    
    gc.collect()  # Force garbage collection
    final_objects = len(gc.get_objects())
    
    # Object count should not have increased significantly
    object_growth = final_objects - initial_objects
    assert object_growth < 1000, f"Potential memory leak: {object_growth} new objects created"


def test_add_with_lambda_functions():
    """Test with lambda functions - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(lambda: 5, 10)
    with pytest.raises(TypeError):
        add(5, lambda: 10)


def test_add_with_callable_objects():
    """Test with callable objects - should fail with TypeError"""
    class CallableNum:
        def __call__(self):
            return 5

    callable_obj = CallableNum()
    with pytest.raises(TypeError):
        add(callable_obj, 10)
    with pytest.raises(TypeError):
        add(5, callable_obj)


def test_add_with_property_that_raises():
    """Test with objects that have properties that raise exceptions"""
    class BadNumber:
        @property
        def real(self):
            raise ValueError("This property raises an error")
        
        def __str__(self):
            return "bad_number"
    
    bad_num = BadNumber()
    with pytest.raises((TypeError, ValueError)):
        add(bad_num, 5)


def test_add_fuzzing_with_random_inputs():
    """Basic fuzzing test with various random-looking inputs"""
    import random
    
    # Generate random test cases that should fail
    bad_inputs = [
        ("abc", 5),
        (5, None),
        ([], 5),
        (5, {}),
        (float('nan'), 5),
        (float('inf'), 5),
        (lambda x: x, 5),
        (object(), object()),
    ]
    
    for a, b in bad_inputs:
        with pytest.raises((TypeError, ValueError)):
            add(a, b)


def test_add_with_infected_decimal_context():
    """Test with corrupted decimal context"""
    # Temporarily change decimal context in a destructive way
    old_context = decimal.getcontext()
    decimal.setcontext(decimal.Context(
        prec=1, 
        rounding=decimal.ROUND_DOWN,
        traps=[decimal.InvalidOperation, decimal.DivisionByZero]
    ))
    
    try:
        result = add(1.999, 2.999)
        # This might result in unexpected behavior due to low precision
        assert result != 4.0, "Decimal context manipulation had unexpected effect"
    except decimal.InvalidOperation:
        # This is expected due to the traps setting
        pass
    finally:
        # Restore a good context
        decimal.setcontext(decimal.DefaultContext)


def test_add_symmetry_with_different_types():
    """Test commutative property with different input types"""
    # These should all have the same result
    result1 = add(1, 2.0)  # int + float
    result2 = add(2.0, 1)  # float + int
    
    assert result1 == result2, f"Commutative property failed: {result1} != {result2}"


def test_add_with_subclass_of_int_float():
    """Test with subclasses of int/float"""
    class MyInt(int):
        pass
    
    class MyFloat(float):
        pass
    
    my_int = MyInt(5)
    my_float = MyFloat(3.0)
    
    # These should work since they're still instances of int/float
    result1 = add(my_int, 2)
    result2 = add(2.0, my_float)
    
    assert result1 == 7
    assert result2 == 5.0


def test_add_extremely_precise_decimals():
    """Test with extremely precise decimal values"""
    # Create high-precision values as strings to avoid precision loss during assignment
    val1_str = "0.1000000000000000055511151231257827021181583404541015625"
    val2_str = "0.200000000000000011102230246251565404236316680908203125"
    
    # Convert to float
    val1 = float(val1_str)
    val2 = float(val2_str)
    
    result = add(val1, val2)
    expected = float(val1_str) + float(val2_str)  # Native float addition
    
    assert result == expected, f"High precision addition failed: {result} vs {expected}"


def test_add_underflow_to_subnormal():
    """Test addition that results in subnormal numbers"""
    # Subnormal numbers are smaller than the smallest normal number
    subnormal1 = sys.float_info.min / 2
    subnormal2 = sys.float_info.min / 3
    
    result = add(subnormal1, subnormal2)
    expected = subnormal1 + subnormal2
    
    assert result == expected, f"Subnormal addition failed: {result} vs {expected}"


def test_add_with_special_methods():
    """Test with objects that have special numeric methods"""
    class CustomNumber:
        def __init__(self, value):
            self.value = value
        
        def __float__(self):
            # This could be used to convert to float
            return float(self.value)
        
        def __int__(self):
            return int(self.value)
    
    # This should fail even if the object has conversion methods
    num_obj = CustomNumber(5)
    with pytest.raises(TypeError):
        add(num_obj, 10)
    
    with pytest.raises(TypeError):
        add(10, num_obj)


def test_add_zero_vs_negative_zero():
    """Test behavior with zero and negative zero"""
    import struct
    
    # Verify that +0.0 and -0.0 are different in binary representation
    pos_zero_bits = struct.unpack('>Q', struct.pack('>d', 0.0))[0]
    neg_zero_bits = struct.unpack('>Q', struct.pack('>d', -0.0))[0]
    
    # Add them together
    result = add(0.0, -0.0)
    expected = 0.0
    
    assert result == expected, f"Zero addition failed: {result}"
    # The result should be +0.0, not -0.0


def test_add_with_different_radix():
    """Test with numbers represented in different bases"""
    # This is more about string input handling
    # The function should reject these
    with pytest.raises(TypeError):
        add("0xFF", 10)  # Hexadecimal string
    with pytest.raises(TypeError):
        add("0o10", 5)   # Octal string
    with pytest.raises(TypeError):
        add("0b1010", 10)  # Binary string


def test_add_precision_loss_accumulation():
    """Test for accumulated precision loss over multiple additions"""
    result = 0.0
    for i in range(10000):
        result = add(result, 0.1)
    
    # Expected result is 1000.0, but precision loss might occur
    expected = 1000.0
    # This test might fail due to accumulated floating point errors
    assert abs(result - expected) < 1e-10, f"Accumulated error too large: {abs(result - expected)}"


def test_add_rounding_consistency():
    """Test rounding behavior consistency"""
    # Test values that might have different rounding behavior
    values_to_test = [
        (0.1, 0.2),
        (1/3, 2/3),
        (0.125, 0.375),
        (0.01, 0.02),
        (1e-100, 1e-100)
    ]
    
    for a, b in values_to_test:
        result = add(a, b)
        expected = a + b  # Native addition
        # They should be equal
        assert result == expected, f"Rounding inconsistency for {a} + {b}: got {result}, expected {expected}"


def test_add_error_message_consistency():
    """Test that error messages are consistent and informative"""
    # Test various error conditions and check error messages
    with pytest.raises(TypeError, match=r".*a.*int.*float.*bool.*"):
        add(True, 5)
    
    with pytest.raises(TypeError, match=r".*b.*int.*float.*"):
        add(5, "not_a_number")
    
    with pytest.raises(ValueError, match=r".*finite.*"):
        add(float('nan'), 5)


def test_add_very_close_to_overflow():
    """Test addition that would be very close to the overflow boundary"""
    # Find a number that when added to itself approaches overflow
    max_finite = (sys.float_info.max / 2) * 1.99  # Very close to the overflow point
    # This might cause problems if not handled properly
    result = add(max_finite, max_finite)
    # This test should fail because the result should be infinity
    assert not math.isinf(result), "Result should not be infinite"


def test_add_with_corrupted_memory_pattern():
    """Test behavior with potentially corrupted memory patterns"""
    # Create special float values that might cause issues
    special_values = [
        float.fromhex('0x1.0p-1074'),  # Smallest positive subnormal
        float.fromhex('0x1.0p-1022'),  # Smallest positive normal
        float.fromhex('0x1.fffffffffffffp+1023')  # Largest finite value
    ]
    
    for i, val1 in enumerate(special_values):
        for j, val2 in enumerate(special_values):
            if i != j:
                result = add(val1, val2)
                expected = val1 + val2
                assert result == expected, f"Special value addition failed: {val1} + {val2}"


def test_add_zero_division_like_errors():
    """Test for errors similar to division by zero but in addition context"""
    # Addition doesn't have division by zero, but we can test with problematic values
    problematic_values = [
        (float('inf'), float('-inf')),  # inf - inf = NaN
        (float('nan'), float('inf')),
        (float('nan'), float('-inf'))
    ]
    
    for a, b in problematic_values:
        with pytest.raises(ValueError):
            add(a, b)


def test_add_with_context_manager_side_effects():
    """Test if the function has unwanted side effects on decimal context"""
    # Test original precision
    original_prec = decimal.getcontext().prec
    
    # Call the function multiple times
    for _ in range(100):
        add(1.23, 4.56)
    
    # Check if precision was changed
    final_prec = decimal.getcontext().prec
    assert original_prec == final_prec, f"Context manager had side effects: {original_prec} -> {final_prec}"


def test_add_unicode_numeric_strings():
    """Test with unicode numeric strings - should fail with TypeError"""
    with pytest.raises(TypeError):
        add("5", 10)  # ASCII string
    with pytest.raises(TypeError):
        add("５", 10)  # Full-width characters
    with pytest.raises(TypeError):
        add("⑤", 10)  # Circled number


def test_add_with_numpy_like_arrays():
    """Test with array-like objects - should fail with TypeError"""
    # Create a simple array-like object
    class SimpleArray:
        def __init__(self, values):
            self.values = values
        
        def __str__(self):
            return str(self.values)
    
    arr1 = SimpleArray([1, 2])
    arr2 = SimpleArray([3, 4])
    
    with pytest.raises(TypeError):
        add(arr1, 5)
    with pytest.raises(TypeError):
        add(5, arr2)
    with pytest.raises(TypeError):
        add(arr1, arr2)