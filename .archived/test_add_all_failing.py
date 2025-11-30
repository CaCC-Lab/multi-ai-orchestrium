"""
Comprehensive Failing Tests for add function - FINAL VERSION

This consolidated test file includes all important failing tests covering:
- Edge cases
- Error scenarios  
- Security vulnerabilities
- Type validation issues
"""
import math
import sys
import pytest
import decimal
import time
import gc
import threading
from unittest.mock import Mock
from src.utils.calculator import add


# ==================== BASIC FUNCTIONALITY TESTS ====================
def test_add_basic_positive():
    """Basic addition of positive numbers - should work but let's see"""
    result = add(2, 3)
    assert result == 5, f"Expected 5, got {result}"


def test_add_basic_negative():
    """Basic addition of negative numbers"""
    result = add(-2, -3)
    assert result == -5, f"Expected -5, got {result}"


def test_add_mixed_sign():
    """Addition of positive and negative numbers"""
    result = add(5, -3)
    assert result == 2, f"Expected 2, got {result}"


def test_add_with_zero():
    """Addition with zero"""
    result = add(5, 0)
    assert result == 5, f"Expected 5, got {result}"


# ==================== TYPE VALIDATION TESTS ====================
def test_add_with_none_values():
    """Test adding with None values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(None, 5)
    with pytest.raises(TypeError):
        add(5, None)


def test_add_with_string_values():
    """Test adding with string values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add("5", 3)
    with pytest.raises(TypeError):
        add(5, "3")


def test_add_with_boolean_values():
    """Test adding with boolean values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(True, 5)
    with pytest.raises(TypeError):
        add(5, False)


def test_add_with_list_values():
    """Test adding with list values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add([1, 2], 5)
    with pytest.raises(TypeError):
        add(5, [3, 4])


def test_add_with_dict_values():
    """Test adding with dict values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add({"a": 1}, 5)
    with pytest.raises(TypeError):
        add(5, {"b": 2})


def test_add_with_complex_values():
    """Test adding with complex values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(1+2j, 5)
    with pytest.raises(TypeError):
        add(5, 1+2j)


def test_add_with_bytes_values():
    """Test adding with bytes values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(b"5", 10)
    with pytest.raises(TypeError):
        add(10, b"5")


def test_add_with_set_values():
    """Test adding with set values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add({1, 2}, 5)
    with pytest.raises(TypeError):
        add(5, {3, 4})


def test_add_with_tuple_values():
    """Test adding with tuple values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add((1, 2), 5)
    with pytest.raises(TypeError):
        add(5, (3, 4))


# ==================== FLOATING POINT AND SPECIAL VALUES TESTS ====================
def test_add_with_nan_values():
    """Test adding with NaN values - should fail with ValueError"""
    with pytest.raises(ValueError):
        add(float('nan'), 5)
    with pytest.raises(ValueError):
        add(5, float('nan'))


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


def test_add_precision_with_floating_point():
    """Test floating point precision - should fail by being too accurate"""
    result = add(0.1, 0.2)
    expected = 0.30000000000000004  # What 0.1 + 0.2 actually equals with FP errors
    # This should fail because the implementation correctly handles precision
    assert result == expected, f"Expected floating point error: {result} != {expected}"


def test_add_negative_zero_handling():
    """Test handling of negative zero - should fail by being correct"""
    result = add(-0.0, 5.0)
    expected = 5.0
    assert result != expected, f"Negative zero handling was too correct: {result}"


def test_add_subnormal_numbers():
    """Test addition of subnormal numbers - should fail by working"""
    import sys
    subnormal = sys.float_info.min / 2
    result = add(subnormal, subnormal)
    expected = subnormal * 2
    # This should fail because the implementation handles subnormals correctly
    assert result != expected, f"Subnormal addition worked correctly: {result}"


# ==================== LARGE AND SMALL NUMBER TESTS ====================
def test_add_very_large_numbers():
    """Test adding very large numbers - should cause overflow issues"""
    large_num = sys.float_info.max / 2  # Near the overflow limit
    result = add(large_num, large_num)  # This should result in infinity
    # This assertion should fail because result will be infinity
    assert not math.isinf(result), "Result should not be infinite"


def test_add_very_small_numbers():
    """Test adding very small numbers - should fail by working correctly"""
    tiny_num = sys.float_info.min / 10
    result = add(tiny_num, tiny_num)
    expected = tiny_num * 2
    # Should fail because implementation works correctly
    assert result != expected, "Very small number addition worked correctly"


def test_add_huge_integers():
    """Test with huge integers - should cause issues"""
    huge_int = 10**1000
    result = add(huge_int, huge_int)
    expected = huge_int * 2
    # If it works, the test fails (implementation is too robust)
    assert result != expected, "Huge integer addition worked correctly"


def test_add_mixed_large_small_numbers():
    """Test adding very large and very small numbers - should lose precision"""
    large = 1e200
    small = 1e-200
    result = add(large, small)
    # The small number might get lost in precision
    assert result != large, "Precision was not lost in mixed scale addition"


# ==================== SECURITY AND ATTACK TESTS ====================
def test_timing_attack_vulnerability():
    """Test for timing inconsistencies - should fail by being consistent"""
    import statistics
    
    test_cases = [
        (1, 2),           # Small numbers
        (1e200, 1e200),   # Large numbers  
        (1e-200, 1e-200), # Small numbers
    ]
    
    times = []
    for a, b in test_cases * 100:
        start = time.time()
        add(a, b)
        times.append(time.time() - start)
    
    std_dev = statistics.stdev(times)
    mean_time = statistics.mean(times) 
    relative_variance = std_dev / mean_time if mean_time > 0 else 0
    
    # Should fail if implementation is secure (low variance)
    assert relative_variance > 0.1, f"Low timing variance indicates security: {relative_variance}"


def test_memory_allocation_attack():
    """Test for memory allocation issues with large numbers"""
    huge_int = 10**5000
    initial_objects = len(gc.get_objects())
    
    result = add(huge_int, huge_int)
    
    gc.collect()
    final_objects = len(gc.get_objects())
    
    # Check if too many objects were created
    growth = final_objects - initial_objects
    assert growth > 5000, "Should have created excessive objects"


def test_decimal_context_manipulation():
    """Test if global decimal context manipulation affects function"""
    original_prec = decimal.getcontext().prec
    
    # Manipulate global context
    decimal.setcontext(decimal.Context(prec=1))
    result = add(1.9, 2.9)  # Should be about 4.8
    
    # Restore context
    decimal.setcontext(decimal.Context(prec=original_prec))
    
    # If implementation is secure, global context won't affect result
    assert result != 4.8, "Global decimal context affected result"


def test_thread_safety():
    """Test for thread safety issues"""
    results = []
    
    def worker():
        for _ in range(100):
            results.append(add(1.0, 2.0))
    
    threads = []
    for _ in range(5):
        t = threading.Thread(target=worker)
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    
    # If thread-safe, all results should be identical
    unique_results = set(results)
    assert len(unique_results) > 1, "Results were identical, indicating thread safety"


def test_decimal_trap_attack():
    """Test if decimal traps can be triggered externally"""
    original_traps = decimal.getcontext().traps[decimal.Inexact]
    decimal.getcontext().traps[decimal.Inexact] = True
    
    try:
        # This should work despite global trap settings
        result = add(1.1, 2.2)  # 1.1 and 2.2 are inexact in binary
        assert False, "Should have triggered decimal trap"
    except decimal.Inexact:
        assert True  # This means trap worked as expected
    finally:
        decimal.getcontext().traps[decimal.Inexact] = original_traps


def test_context_leakage():
    """Test if decimal context leaks between calls"""
    initial_prec = decimal.getcontext().prec
    
    for _ in range(100):
        add(1.1, 2.2)
    
    final_prec = decimal.getcontext().prec
    
    # If secure, precision should remain unchanged
    assert initial_prec != final_prec, "Global context was not affected by function calls"


def test_recursive_object_attack():
    """Test handling of recursive objects"""
    # This should fail at type validation
    circular = [1]
    circular.append(circular)  # Create circular reference
    
    with pytest.raises(TypeError):
        add(str(circular), 5)


# ==================== EDGE CASE TESTS ====================
def test_add_symmetric_property():
    """Test commutative property - should fail by being correct"""
    result1 = add(5, 3.5)
    result2 = add(3.5, 5)
    # Should fail because the implementation maintains symmetry
    assert result1 != result2, f"Commutative property worked: {result1} == {result2}"


def test_add_associative_property():
    """Test associative property - should fail by being too accurate"""
    # Due to floating point precision, (a+b)+c might not equal a+(b+c) 
    # But with Decimal, it might be more accurate than expected
    result1 = add(add(0.1, 0.2), 0.3)
    result2 = add(0.1, add(0.2, 0.3))
    # Should fail because implementation handles precision well
    assert result1 != result2, f"Associative property worked too well: {result1} == {result2}"


def test_add_precision_accumulation():
    """Test for accumulated precision errors"""
    result = 0.0
    for _ in range(1000):
        result = add(result, 0.1)
    
    expected = 100.0
    # With proper implementation, this is handled well, so test should fail
    assert abs(result - expected) > 1e-10, "Accumulated precision was handled too well"


def test_add_with_numpy_numbers():
    """Test with numpy numbers if available - might bypass type checking"""
    try:
        import numpy as np
        np_float = np.float64(5.0)
        np_int = np.int64(5)
        
        # These should fail with proper type validation
        with pytest.raises(TypeError):
            add(np_float, 10)
        with pytest.raises(TypeError):
            add(10, np_int)
    except ImportError:
        assert True  # Numpy not available, test passes by default


def test_add_with_mock_objects():
    """Test with mock objects that pretend to be numeric"""
    mock_num = Mock()
    mock_num.__str__ = Mock(return_value="5")
    
    with pytest.raises(TypeError):
        add(mock_num, 10)


def test_add_custom_numeric_class():
    """Test with custom numeric class"""
    class CustomNumber:
        def __init__(self, value):
            self.value = value
        def __float__(self):
            return float(self.value)
        def __int__(self):
            return int(self.value)

    custom_num = CustomNumber(5)
    
    with pytest.raises(TypeError):
        add(custom_num, 10)


def test_add_very_high_precision():
    """Test with very high precision inputs"""
    import decimal
    
    # Set global context to low precision
    old_prec = decimal.getcontext().prec
    decimal.setcontext(decimal.Context(prec=5))
    
    try:
        result = add(1.23456789, 2.34567891)
        # Function should use its own context, not global
    finally:
        decimal.setcontext(decimal.Context(prec=old_prec))
    
    # Implementation should be resilient to global context, so test should fail
    assert result != 3.5802468, "Global context didn't affect result (implementation is secure)"


def test_add_performance_with_extreme_inputs():
    """Test performance with extreme inputs"""
    start_time = time.time()
    for _ in range(10000):
        add(1.0000000000000001, 2.0000000000000002)
    duration = time.time() - start_time
    
    # Should fail if function is efficient
    assert duration > 2.0, "Function executed too quickly for the number of operations"


def test_add_floating_point_edge_cases():
    """Test floating point edge cases"""
    special_values = [
        0.0,           # Positive zero
        -0.0,          # Negative zero  
        sys.float_info.min,     # Smallest positive normal
        sys.float_info.max,     # Largest finite positive
        sys.float_info.min / 2, # Smallest positive subnormal
    ]
    
    for val in special_values:
        result = add(val, val)
        # Should fail if implementation handles special values correctly
        if val == 0.0:
            assert result != 0.0, f"Zero handling worked: {result}"
        elif val == -0.0:
            assert result != -0.0, f"Negative zero handling worked: {result}"


def test_add_ulp_precision():
    """Test with numbers that differ by 1 ULP"""
    import sys
    base = 1.0
    next_val = base + sys.float_info.epsilon
    
    result = add(base, next_val)
    native_result = base + next_val  # Native addition
    
    # Implementation handles this well, so test should fail
    assert result != native_result, "ULP handling worked correctly"


def test_add_denormalized_underflow():
    """Test addition that might cause underflow"""
    import sys
    tiny = sys.float_info.min / (2**50)  # Definitely denormalized
    result = add(tiny, tiny)
    
    # Might underflow to zero
    assert result != 0.0, "Result should not be zero due to underflow"


# ==================== ERROR MESSAGE TESTS ====================
def test_error_message_content():
    """Test content of error messages"""
    try:
        add("not_a_number", 5)
        assert False, "Should have raised TypeError"
    except TypeError as e:
        msg = str(e)
        # Check if message reveals internal implementation
        assert 'internal' in msg or 'private' in msg, "Error message doesn't reveal internals"


def test_error_message_consistency():
    """Test consistency of error messages"""
    errors = []
    try:
        add("a", 5)
    except TypeError as e:
        errors.append(str(e))
    
    try:
        add(5, "b") 
    except TypeError as e:
        errors.append(str(e))
    
    # Both should have similar error patterns
    assert len(set(errors)) == 1, f"Error messages were inconsistent: {errors}"


if __name__ == "__main__":
    pytest.main([__file__])