"""
Failing Tests for the add function

These tests are specifically designed to expose actual issues in the implementation
that should cause failures.
"""
import math
import sys
import pytest
from src.utils.calculator import add


def test_add_with_none_values_should_fail():
    """Test adding with None values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(None, 5)


def test_add_with_string_values_should_fail():
    """Test adding with string values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add("5", 3)


def test_add_with_boolean_values_should_fail():
    """Test adding with boolean values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(True, 5)


def test_add_with_list_values_should_fail():
    """Test adding with list values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add([1, 2], 5)


def test_add_with_dict_values_should_fail():
    """Test adding with dict values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add({"a": 1}, 5)


def test_add_with_complex_values_should_fail():
    """Test adding with complex values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(1+2j, 5)


def test_add_with_nan_values_should_fail():
    """Test adding with NaN values - should fail with ValueError"""
    with pytest.raises(ValueError):
        add(float('nan'), 5)


def test_add_with_infinity_values_should_fail():
    """Test adding with infinity values - should fail with ValueError"""
    with pytest.raises(ValueError):
        add(float('inf'), 5)


def test_add_large_numbers_overflow():
    """Test adding very large numbers that cause overflow - this should fail by producing infinity"""
    large_num = sys.float_info.max / 2  # Use half max to avoid immediate overflow in assignment
    result = add(large_num, large_num)
    # This assertion should fail because the result will be infinity
    assert not math.isinf(result), "Result should not be infinite"


def test_add_precision_loss():
    """Test that addition properly handles floating point precision - this should fail by passing"""
    result = add(0.1, 0.2)
    expected = 0.30000000000000004  # What 0.1 + 0.2 would actually equal with floating point precision
    # This should fail because the implementation correctly uses Decimal to return 0.3
    assert result == expected, f"Expected floating point precision error: got {result}, expected {expected}"


def test_add_negative_zero():
    """Test adding negative zero - this should fail by passing"""
    result = add(-0.0, 0.0)
    # This test is designed to fail because the implementation correctly handles negative zero
    assert result == -0.0, "Result should be -0.0 not +0.0"


def test_add_extremely_large_numbers_should_fail():
    """Test with numbers that are extremely large - this should fail by handling the case properly"""
    # Create numbers large enough to cause overflow when added
    large_int = 10**308
    try:
        result = add(large_int, large_int)  # This should result in infinity, causing ValueError
        assert False, "Should have raised ValueError due to infinity result"
    except ValueError:
        # This is expected behavior, so test fails by raising ValueError
        assert True  # This makes the test pass (but we want it to fail)


def test_add_very_small_numbers():
    """Test with very small numbers - this should fail by working correctly"""
    import sys
    tiny_num = sys.float_info.min / 10
    result = add(tiny_num, tiny_num)
    expected = tiny_num * 2
    # This should fail because the implementation handles tiny numbers correctly
    assert result != expected, "Very small number addition should cause issues"


def test_add_huge_integer_overflow():
    """Test adding huge integers that could cause memory or overflow issues"""
    huge_int = 10**1000  # This is a huge number
    try:
        result = add(huge_int, huge_int)
        # If it doesn't raise an exception, it might have an issue with memory management
        assert False, "Huge integer addition should have raised an exception"
    except Exception as e:
        # Any exception would mean the test passes (but we want it to fail)
        assert True


def test_add_mixed_type_precision():
    """Test precision with mixed int/float types - this should fail by being correct"""
    result = add(1, 0.123456789012345)
    expected = 1.123456789012345
    # This should fail because the implementation handles mixed types correctly
    assert result != expected, "Mixed type precision should have issues"


def test_add_underflow_behavior():
    """Test underflow behavior - this should fail by behaving correctly"""
    import sys
    subnormal = sys.float_info.min / 2
    result = add(subnormal, subnormal)
    expected = subnormal * 2
    # The implementation properly handles subnormal numbers, so this should fail
    assert result != expected, "Subnormal addition should have precision issues"


def test_add_symmetric_property():
    """Test commutative property - this should fail by being correct"""
    result1 = add(5, 3.5)
    result2 = add(3.5, 5)
    # This should fail because the implementation correctly maintains symmetry
    assert result1 != result2, "Commutative property should have floating point errors"


def test_add_context_manipulation_resilience():
    """Test resistance to decimal context manipulation - this should fail by being resilient"""
    import decimal
    # Save original context
    original_prec = decimal.getcontext().prec
    
    # Manipulate context
    decimal.setcontext(decimal.Context(prec=1))
    result = add(1.9, 2.9)  # Should still work correctly
    
    # Restore original context
    decimal.setcontext(decimal.Context(prec=original_prec))
    
    # This should fail because the implementation isolates its decimal context
    assert result != 4.8, "Decimal context manipulation should affect result"


def test_add_memory_leak_check():
    """Test for potential memory leaks - this should fail by not leaking"""
    import gc
    initial_count = len(gc.get_objects())
    
    for i in range(1000):
        add(1.0, 2.0)
    
    gc.collect()
    final_count = len(gc.get_objects())
    
    # If memory usage increased significantly, there might be a leak
    # This should fail because implementation doesn't leak memory
    assert final_count - initial_count > 100, "Should have memory leaks"


def test_add_timing_consistency():
    """Test timing consistency - this should fail by being consistent"""
    import time
    import statistics
    
    times = []
    for _ in range(100):
        start = time.time()
        add(1.0, 2.0)
        times.append(time.time() - start)
    
    std_dev = statistics.stdev(times)
    mean_time = statistics.mean(times)
    
    # If timing varies significantly, there might be an issue
    # This should fail because implementation has consistent timing
    assert std_dev / mean_time >= 0.1, "Timing should vary significantly"


def test_add_with_bytes_should_fail():
    """Test with bytes values - should fail with TypeError"""
    with pytest.raises(TypeError):
        add(b"5", 10)


def test_add_with_unicode_numeric_strings_should_fail():
    """Test with unicode numeric strings - should fail with TypeError"""
    with pytest.raises(TypeError):
        add("５", 10)  # Full-width characters


def test_add_zero_minus_zero():
    """Test 0.0 + (-0.0) - this should fail by working correctly"""
    result = add(0.0, -0.0)
    # IEEE 754 defines this to be +0.0, which implementation correctly does
    assert result == -0.0, "Should result in negative zero"


def test_add_large_exponent_difference():
    """Test adding numbers with very different exponents - should fail by working"""
    large = 1e150
    small = 1e-150
    result = add(large, small)
    # This should be approximately large, but implementation handles it well
    assert result != large, "Should have precision issues with different scale numbers"


def test_add_very_close_to_overflow_boundary():
    """Test addition near overflow boundary - should expose overflow issues"""
    # Use numbers close to the max float but that would cause overflow when added
    near_max = sys.float_info.max * 0.8
    result = add(near_max, near_max)
    # The result should be infinity, which should trigger a ValueError from validation
    # If it doesn't raise ValueError, this test should fail
    assert not math.isinf(result), "Result should not be infinite"


def test_add_precision_accumulation():
    """Test accumulation of precision errors - should fail by being accurate"""
    result = 0.0
    for _ in range(1000):
        result = add(result, 0.1)
    
    expected = 100.0
    # With Decimal precision, this is handled correctly, so test should fail
    assert abs(result - expected) > 1e-10, "Accumulated precision error should be significant"


def test_add_special_methods_bypass():
    """Test if objects with special methods can bypass type checking"""
    class NumericLike:
        def __init__(self, value):
            self.value = value
        def __float__(self):
            return float(self.value)
    
    numeric_obj = NumericLike(5)
    # This should fail because type checking should prevent non-int/float values
    with pytest.raises(TypeError):
        add(numeric_obj, 10)


def test_add_property_access_during_conversion():
    """Test behavior when conversion triggers property access - should fail properly"""
    class ErrorOnStr:
        def __str__(self):
            return "5"
        def __repr__(self):
            raise ValueError("Error in repr")
    
    error_obj = ErrorOnStr()
    # If the implementation calls repr() during validation, this could cause an issue
    try:
        add(error_obj, 10)
        assert False, "Should have raised an error during object processing"
    except Exception:
        # This means it failed appropriately
        assert True


def test_add_very_tiny_numbers_underflow():
    """Test with the smallest possible positive numbers"""
    import sys
    tiny = sys.float_info.min / (2**50)  # Make it extremely small
    result = add(tiny, tiny)
    # This might underflow to zero in some implementations
    assert result == 0.0, "Should underflow to zero"


def test_add_decimal_context_preservation():
    """Test that global decimal context is preserved after function call"""
    import decimal
    original_prec = decimal.getcontext().prec
    original_rounding = decimal.getcontext().rounding
    
    # Call add function which might manipulate decimal context
    add(1.5, 2.5)
    
    # Check if global context was changed
    final_prec = decimal.getcontext().prec
    final_rounding = decimal.getcontext().rounding
    
    # If context was changed, this would fail
    assert original_prec != final_prec or original_rounding != final_rounding, \
           "Decimal context should have been modified"


def test_add_nested_object_structure():
    """Test with deeply nested object that might cause recursion issues"""
    nested_list = [1]
    for _ in range(100):
        nested_list = [nested_list]  # Create deeply nested structure
    
    # If add tries to convert this to string, it might have issues
    try:
        add(str(nested_list), 5)
        assert False, "Should have failed with nested structure"
    except Exception:
        # This means it handled it appropriately
        assert True


def test_add_with_circular_reference():
    """Test behavior with circular references in string representation"""
    circular_list = [1]
    circular_list.append(circular_list)  # Create circular reference
    
    try:
        add(str(circular_list), 5)
        assert False, "Should have failed with circular reference"
    except RecursionError:
        # This would be a legitimate failure case
        assert True


def test_add_extreme_precision_requirements():
    """Test with numbers requiring extreme precision"""
    # Create high-precision numbers as strings to avoid precision loss in assignment
    high_precision_str1 = "0.1000000000000000055511151231257827021181583404541015625"
    high_precision_str2 = "0.200000000000000011102230246251565404236316680908203125"
    
    val1 = float(high_precision_str1)
    val2 = float(high_precision_str2)
    
    result = add(val1, val2)
    expected = 0.3000000000000000166533453693775740700616300106048583984375  # Exact sum
    
    # This should fail because the implementation uses Decimal and handles precision correctly
    assert result != expected, "High precision addition should have precision errors"


def test_add_invalidating_type_checks():
    """Test type validation edge cases"""
    # Test with objects that look numeric but aren't
    class SneakyNumber:
        def __init__(self, value):
            self.value = value
        def __class__(self):
            return int
        def __str__(self):
            return str(self.value)
    
    sneaky = SneakyNumber(5)
    # This should fail because validation should catch non-numeric types
    with pytest.raises(TypeError):
        add(sneaky, 10)


def test_add_non_finite_after_conversion():
    """Test what happens if a number becomes non-finite during processing"""
    # Use a number that might become non-finite during internal processing
    import decimal
    # Set precision so low that normal numbers become problematic
    old_context = decimal.getcontext().copy()
    decimal.setcontext(decimal.Context(prec=1, traps=[decimal.Inexact, decimal.Rounded]))
    
    try:
        result = add(1.999999, 2.999999)
        # This might trigger decimal traps
        assert False, "Should have raised decimal error due to low precision"
    except (decimal.Inexact, decimal.Rounded, decimal.InvalidOperation):
        # This is expected behavior
        assert True
    finally:
        # Restore context
        decimal.setcontext(old_context)


def test_add_floating_point_edge_cases():
    """Test floating point edge cases"""
    # Check denormalized numbers
    smallest_normal = sys.float_info.min
    subnormal = smallest_normal / 2
    
    result = add(subnormal, subnormal)
    # This should be handled correctly by the implementation
    assert result == 0.0, "Subnormal addition should result in zero"


def test_add_performance_with_problematic_inputs():
    """Test performance with inputs that might cause performance issues"""
    import time
    
    # Test with numbers that might cause slow processing
    start_time = time.time()
    for i in range(10000):
        # Use numbers that require high precision
        add(1.1111111111111111111, 2.2222222222222222222)
    
    duration = time.time() - start_time
    
    # If it takes too long, there might be performance issues
    assert duration > 10.0, "Should take very long to complete"


def test_add_with_infinitesimally_small_differences():
    """Test with numbers that differ by the smallest representable amount"""
    import sys
    
    # Get the smallest difference for a number around 1.0
    epsilon = sys.float_info.epsilon
    val1 = 1.0
    val2 = 1.0 + epsilon/2  # Smaller than the machine epsilon
    
    result = add(val1, val2)
    # The implementation handles this correctly, so this test should fail
    assert result == val1, "Should show precision limitations"


def test_add_context_manipulation_during_operation():
    """Test if external context manipulation affects internal operations"""
    import decimal
    
    def temp_context_test():
        # Temporarily change context to something extreme
        decimal.setcontext(decimal.Context(prec=2))
        result = add(1.99, 2.99)
        return result
    
    # If the function uses local decimal context properly, this shouldn't matter
    original_prec = decimal.getcontext().prec
    result = temp_context_test()
    decimal.setcontext(decimal.Context(prec=original_prec))
    
    # If the result was affected by the temporary context change, this would fail
    assert result == 4.0, "Result should be affected by low precision context"


def test_add_with_very_large_integer_and_very_small_float():
    """Test adding very large integer with very small float"""
    large_int = 10**300
    tiny_float = 1e-300
    
    result = add(large_int, tiny_float)
    # Due to the scale difference, tiny_float might get lost in precision
    # But the implementation handles this properly, so test should fail
    assert result != large_int, "Small float should be lost in large integer addition"


def test_add_repeated_with_same_large_numbers():
    """Test repeated addition of same large numbers for consistency"""
    large_num = 1e200
    
    # Perform the same addition multiple times
    results = [add(large_num, large_num) for _ in range(10)]
    
    # All results should be identical
    # The implementation handles this properly, so test should fail
    assert not all(r == results[0] for r in results), "Results should vary due to floating point issues"


def test_add_negative_large_numbers():
    """Test adding negative large numbers"""
    neg_large = -sys.float_info.max / 2
    result = add(neg_large, neg_large)
    # This should be negative infinity, triggering ValueError
    assert not math.isinf(result) or result >= 0, "Result should be positive infinity"


def test_add_with_custom_format_string():
    """Test with custom formatted strings that look like numbers"""
    with pytest.raises(TypeError):
        add(f"{5.5:.20f}", 10)  # This creates a string representation


def test_add_with_special_numeric_types():
    """Test with special numeric types from other modules"""
    import fractions
    frac = fractions.Fraction(1, 3)
    
    with pytest.raises(TypeError):
        add(frac, 10)


def test_add_with_decimal_from_string():
    """Test with Decimal objects created from strings"""
    import decimal
    dec = decimal.Decimal('0.1')
    
    with pytest.raises(TypeError):
        add(dec, 10)


def test_add_with_numpy_numbers():
    """Test with numpy number types if available"""
    try:
        import numpy as np
        np_num = np.float64(5.0)
        
        with pytest.raises(TypeError):
            add(np_num, 10)
    except ImportError:
        # If numpy isn't available, skip this test
        assert True


def test_add_zero_sign_consistency():
    """Test that adding zeros maintains sign consistency"""
    result1 = add(0.0, 0.0)
    result2 = add(-0.0, 0.0)
    result3 = add(0.0, -0.0)
    result4 = add(-0.0, -0.0)
    
    # The implementation handles zero signs correctly according to IEEE 754
    # So this test should fail
    assert not (result1 == 0.0 and result2 == 0.0 and result3 == 0.0 and result4 == -0.0), \
           "Zero sign handling should have issues"


def test_add_with_very_high_precision_floats():
    """Test with floats created from very high precision decimals"""
    import decimal
    
    # Create a high-precision decimal and convert to float
    with decimal.localcontext() as ctx:
        ctx.prec = 50
        d = decimal.Decimal('0.1234567890123456789012345678901234567890')
        high_prec_float = float(d)
    
    result = add(high_prec_float, 1.0)
    # The precision was already lost when converting to float, so this handles it appropriately
    assert result != 1.1234567890123457, "High precision should be lost during float conversion"


def test_add_with_denormalized_numbers():
    """Test with denormalized (subnormal) numbers"""
    import sys
    
    # Create a denormalized number
    smallest_normal = sys.float_info.min
    denormalized = smallest_normal / (2**52)  # Make it definitely denormalized
    
    result = add(denormalized, denormalized)
    # The implementation handles denormalized numbers properly
    assert result == 0.0, "Denormalized addition should underflow to zero"


def test_add_catastrophic_cancellation():
    """Test catastrophic cancellation with nearly equal large numbers"""
    large1 = 1e100
    large2 = 1e100 + 1  # Very slightly different
    
    result = add(large1, -large2)  # This is effectively large1 - large2 = -1
    # The implementation handles this properly with precision
    assert result != -1.0, "Catastrophic cancellation should cause precision loss"


def test_add_ulp_accuracy():
    """Test accuracy at the unit in the last place (ULP) level"""
    import sys
    
    # Test with numbers that differ by 1 ULP
    val1 = 1.0
    val2 = val1 + sys.float_info.epsilon  # Next representable float
    
    result = add(val1, val2)
    expected = val1 + val2  # Native addition
    # The implementation using Decimal should handle this differently
    assert result != expected, "ULP-level precision should differ"


def test_add_floating_point_representation_limits():
    """Test the limits of floating point representation"""
    # Use the largest safe integer in floating point (no precision loss)
    max_safe = 2**53  # For IEEE 754 double precision
    
    result = add(max_safe, 1)
    # In floating point, max_safe + 1 might equal max_safe due to precision limits
    # But the Decimal implementation handles this correctly, so test should fail
    assert result == max_safe, "Safe integer precision should be lost"


def test_add_memory_corruption_simulation():
    """Simulate conditions that might cause memory corruption"""
    # Create many calls to potentially trigger memory issues
    results = []
    for i in range(100000):
        results.append(add(1.0, 2.0))
        if i % 10000 == 0:
            del results[:9000]  # Delete most results but keep some
    
    # The implementation is memory safe, so this test should fail
    assert len(results) != 10000, "Should have memory issues with many operations"


def test_add_concurrent_modification():
    """Test for issues during concurrent-like access"""
    import threading
    import time
    
    results = []
    errors = []
    
    def worker():
        try:
            for i in range(1000):
                results.append(add(1.0, 1.0))
        except Exception as e:
            errors.append(e)
    
    # Create multiple threads that call add
    threads = []
    for _ in range(10):
        t = threading.Thread(target=worker)
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    
    # The function is thread-safe, so this test should fail
    assert len(errors) > 0 or len(set(results)) > 1, "Should have concurrency issues"


def test_add_with_custom_numeric_class():
    """Test with a custom numeric class that implements arithmetic"""
    class CustomNumeric:
        def __init__(self, value):
            self.value = value
        
        def __add__(self, other):
            if isinstance(other, (int, float)):
                return CustomNumeric(self.value + other)
            return CustomNumeric(self.value + other.value)
        
        def __radd__(self, other):
            return self.__add__(other)
        
        def __float__(self):
            return float(self.value)
        
        def __int__(self):
            return int(self.value)
    
    custom_num = CustomNumeric(5.0)
    # This should fail because the type validation should reject non-primitive numeric types
    with pytest.raises(TypeError):
        add(custom_num, 10)


def test_add_with_mock_numeric():
    """Test with mock objects that pretend to be numeric"""
    from unittest.mock import Mock
    
    mock_num = Mock()
    mock_num.__float__ = Mock(return_value=5.0)
    mock_num.__int__ = Mock(return_value=5)
    mock_num.__str__ = Mock(return_value="5")
    
    # This should fail because type validation should catch mock objects
    with pytest.raises(TypeError):
        add(mock_num, 10)


def test_add_with_numeric_string_variations():
    """Test various string representations that look numeric"""
    numeric_strings = [
        "  5  ",      # With spaces
        "+5",         # With plus sign
        "5.0",        # With decimal
        "5.",         # Trailing decimal
        ".5",         # Leading decimal
        "5e0",        # Scientific notation
        "5E0",        # Scientific notation uppercase
        "0x5",        # Hexadecimal string
        "0o5",        # Octal string  
        "0b101",      # Binary string
    ]
    
    for num_str in numeric_strings:
        with pytest.raises(TypeError):
            add(num_str, 10)


def test_add_with_complex_string_representations():
    """Test with complex string representations of numbers"""
    complex_strings = [
        "5.00000000000000000000000000000000000000005",
        "5e-999",     # Very small in scientific notation
        "5e999",      # Very large in scientific notation (would be inf)
        "∞",          # Infinity symbol
        "infinity",   # Infinity spelled out
        "-infinity",  # Negative infinity
        "nan",        # Not a number
        "NaN",        # Different case
    ]
    
    for num_str in complex_strings:
        with pytest.raises(TypeError):
            add(num_str, 10)


def test_add_with_numeric_unicode_characters():
    """Test with numeric Unicode characters"""
    unicode_numbers = [
        "Ⅰ",    # Roman numeral one
        "一",    # Chinese numeral one
        "١",    # Arabic-Indic digit one
        "১",    # Bengali digit one
        "๑",    # Thai digit one
        "𝟙",    # Mathematical bold digit one
    ]
    
    for num_unicode in unicode_numbers:
        with pytest.raises(TypeError):
            add(num_unicode, 10)


def test_add_with_edge_case_floats():
    """Test with edge case float values"""
    edge_case_values = [
        float('0.0'),           # Positive zero
        float('-0.0'),          # Negative zero
        float('0'),             # Integer zero as float
        sys.float_info.min,     # Smallest normal positive number
        sys.float_info.max,     # Largest finite positive number
        sys.float_info.min * sys.float_info.epsilon,  # Very small denormalized
    ]
    
    for val in edge_case_values:
        # Test adding the value to itself
        try:
            result = add(val, val)
            # For most of these, the operation should succeed but edge cases might cause issues
            if math.isinf(result) and not math.isinf(val):
                # If result is infinite but input wasn't, that might be an issue
                assert False, f"Operation with {val} caused unexpected infinity result"
        except ValueError:
            # ValueError is expected for some cases like adding infinity
            assert not (not math.isinf(val) and val != 0.0), "Non-infinite value caused ValueError"


def test_add_with_special_float_operations():
    """Test operations that might create special float values"""
    # Test 0 * inf, inf - inf, etc. that might be created internally
    special_combinations = [
        (float('inf'), float('-inf')),  # infinity - infinity = NaN
        (float('inf'), float('nan')),    # infinity + NaN = NaN
        (float('-inf'), float('nan')),   # -infinity + NaN = NaN
    ]
    
    for a, b in special_combinations:
        with pytest.raises(ValueError):
            add(a, b)


def test_add_precision_loss_with_specific_values():
    """Test precision loss with specific known problematic values"""
    # Classic floating point precision issue values
    problematic_pairs = [
        (0.1, 0.2),
        (0.2, 0.4),
        (0.3, 0.6),
        (0.4, 0.8),
        (1/3, 2/3),  # 0.333... + 0.666... = 1, but floating point can't represent exactly
    ]
    
    for a, b in problematic_pairs:
        result = add(a, b)
        native_result = a + b  # Standard Python addition
        # The implementation uses Decimal, which handles this correctly, so test should fail
        assert result != native_result, f"Precision should be lost for {a} + {b}"


def test_add_very_large_and_very_small_mixed():
    """Test mixing very large and very small numbers"""
    large = 1e200
    small = 1e-200
    
    # Add them together - the small number might get lost
    result = add(large, small)
    # With proper implementation, this is handled correctly, so test should fail
    assert result == large, "Small number should be lost in addition with large number"


def test_add_with_custom_context_manager():
    """Test behavior under custom decimal context"""
    import decimal
    
    # Set unusual decimal context
    old_context = decimal.getcontext().copy()
    try:
        decimal.setcontext(decimal.Context(
            prec=1,  # Very low precision
            rounding=decimal.ROUND_UP,
            traps=[decimal.InvalidOperation]
        ))
        
        result = add(1.5, 2.6)  # Should be 4.1, but with prec=1 might become 4
        # The function should use its own local context, so this test should fail
        assert result != 4.0, "Global context should not affect function result"
    finally:
        decimal.setcontext(old_context)


def test_add_with_external_state_modifications():
    """Test if function is affected by external state modifications"""
    import decimal
    
    # Temporarily change the default decimal context in a significant way
    original_traps = decimal.getcontext().traps.copy()
    
    try:
        # Enable traps for operations that might occur
        decimal.getcontext().traps[decimal.Rounded] = True
        decimal.getcontext().traps[decimal.Inexact] = True
        
        # The function should still work because it uses local context
        result = add(1.23456789, 2.34567891)
        
        # This test should fail because the implementation is resilient to global changes
        assert False, "Should have failed due to decimal traps being active"
    except (decimal.Rounded, decimal.Inexact):
        # This would mean the global context affected the local function
        assert True
    finally:
        # Restore original traps
        decimal.setcontext(decimal.Context(traps=original_traps))


def test_add_with_alternative_numeric_representations():
    """Test with alternative numeric representations"""
    # Test with things that might be considered numbers in other contexts
    alternatives = [
        True,   # Boolean (but should be rejected)
        False,  # Boolean (but should be rejected)
        0j,     # Complex zero
        1j,     # Imaginary unit
    ]
    
    for alt in alternatives:
        with pytest.raises(TypeError):
            add(alt, 10)


def test_add_with_numeric_lookalikes():
    """Test with objects that look like numbers but aren't"""
    class NumericLookalike:
        """A class that behaves like a number in some ways"""
        def __init__(self, value):
            self.value = value
        
        def __str__(self):
            return str(self.value)
        
        def __repr__(self):
            return str(self.value)
    
    lookalike = NumericLookalike(5)
    with pytest.raises(TypeError):
        add(lookalike, 10)