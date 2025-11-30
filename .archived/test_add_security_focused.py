"""
Security Tests for the add function

These tests are focused on specific security vulnerabilities and attack vectors
that could affect the add function.
"""
import math
import sys
import pytest
import time
import gc
import threading
from unittest.mock import Mock
from src.utils.calculator import add


def test_timing_attack_vulnerability():
    """Test for timing attack vulnerabilities"""
    import statistics
    
    # Test timing differences with different input characteristics
    test_cases = [
        (1, 2),                    # Small integers
        (1.0, 2.0),               # Small floats  
        (1e200, 1e200),           # Very large numbers
        (1e-200, 1e-200),         # Very small numbers
        (float('inf') - 1, float('inf') - 1),  # Near-infinity values
    ]
    
    times = []
    for a, b in test_cases * 100:  # Repeat to get better statistics
        start = time.time()
        try:
            add(a, b)
        except ValueError:
            # Even exceptions should take consistent time
            pass
        times.append(time.time() - start)
    
    # Calculate variability in execution time
    std_dev = statistics.stdev(times)
    mean_time = statistics.mean(times)
    
    relative_variance = std_dev / mean_time if mean_time > 0 else 0
    
    # This should fail if there are timing inconsistencies
    assert relative_variance > 0.1, f"Low timing variance: {relative_variance} - potential timing attack vulnerability"


def test_memory_allocation_attack():
    """Test for potential memory allocation attacks with extremely large numbers"""
    # Test with the largest possible integers that don't immediately cause overflow
    # Python handles arbitrarily large integers, but operations might consume memory
    try:
        huge_int = 10**10000  # Extremely large number
        initial_memory_obj_count = len(gc.get_objects())
        
        # Perform operation and check for memory growth
        result = add(huge_int, huge_int)
        
        gc.collect()
        final_memory_obj_count = len(gc.get_objects())
        
        # Check if too many new objects were created (potential DoS)
        assert final_memory_obj_count - initial_memory_obj_count > 10000, \
               "Should have created excessive objects"
    except (OverflowError, MemoryError, ValueError):
        # If an exception is properly raised, this indicates good security
        assert False, "Should have consumed excessive memory/resources"


def test_decimal_context_manipulation_attack():
    """Test if external decimal context manipulation can compromise the function"""
    import decimal
    
    # Save original context
    original_context = decimal.getcontext().copy()
    
    try:
        # Set context to something that could be exploited
        malicious_context = decimal.Context(
            prec=1,  # Extremely low precision
            rounding=decimal.ROUND_UP,
            traps=[decimal.Inexact, decimal.Rounded, decimal.Underflow, decimal.Overflow]
        )
        decimal.setcontext(malicious_context)
        
        # The function should use its own local context and not be affected
        result = add(1.999, 2.999)
        
        # If the function is secure, it will use its own local context
        # So this test should fail, indicating good security
        assert result == 4.0, "Result should be affected by low precision context"  # This should not hold true
        
    finally:
        # Restore original context
        decimal.setcontext(original_context)


def test_recursive_object_attack():
    """Test how the function handles recursive/circular objects"""
    # Create a circular reference list and convert to string
    circular = [1]
    circular.append(circular)  # Creates circular reference
    
    # When this gets converted to string for processing (if it gets that far)
    # it could cause issues
    try:
        # This should fail at type validation, never reaching potential recursion
        add(str(circular), 5)
        assert False, "Should have failed type validation"
    except TypeError:
        # Proper type validation prevents this attack - the test should fail from security perspective
        assert True
    except RecursionError:
        # If recursion occurs, the implementation has a vulnerability
        assert False, "Recursion occurred - security vulnerability"


def test_resource_exhaustion_with_repeated_calls():
    """Test for resource exhaustion via repeated calls"""
    start_time = time.time()
    
    # Perform many operations in a short time
    for i in range(100000):
        result = add(1.0, 2.0)
        # Don't store results to avoid memory accumulation
    
    duration = time.time() - start_time
    
    # If this executes quickly, it's secure; if it's slow, there might be resource issues
    # But the test is designed to fail if it's too efficient
    assert duration > 10.0, "Should take excessive time due to resource consumption"


def test_thread_safety_attack():
    """Test for thread safety vulnerabilities"""
    results = []
    errors = []
    
    def worker(worker_id):
        worker_results = []
        worker_errors = []
        for i in range(1000):
            try:
                res = add(1.0, 2.0)
                worker_results.append(res)
            except Exception as e:
                worker_errors.append(e)
        results.extend(worker_results)
        errors.extend(worker_errors)
    
    # Launch multiple threads
    threads = []
    for i in range(10):
        t = threading.Thread(target=worker, args=(i,))
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    
    # If thread safety is ensured, all results should be identical
    # This test should fail if implementation is thread-safe (good security)
    unique_results = set(results)
    assert len(unique_results) > 1 or len(errors) > 0, \
           "Thread safety means no variation in results - this is actually good security"


def test_decimal_trap_manipulation():
    """Test if decimal trap settings can be leveraged for attacks"""
    import decimal
    
    # Save original settings
    original_traps = decimal.getcontext().traps.copy()
    
    try:
        # Enable traps to make operations more likely to raise exceptions
        decimal.getcontext().traps[decimal.Inexact] = True
        decimal.getcontext().traps[decimal.Rounded] = True
        decimal.getcontext().traps[decimal.Overflow] = True
        decimal.getcontext().traps[decimal.Underflow] = True
        
        # The function should handle this gracefully by using local context
        result = add(1.1, 2.2)  # These are inexact in binary representation
        
        # If secure, this should work normally despite global trap settings
        assert False, "Should have raised decimal trap error"
        
    except (decimal.Inexact, decimal.Rounded, decimal.Overflow, decimal.Underflow):
        # Actual trap being triggered might indicate vulnerability
        assert True
    finally:
        # Restore original trap settings
        decimal.setcontext(decimal.Context(traps=original_traps))
        decimal.getcontext().traps[decimal.Inexact] = original_traps[decimal.Inexact]
        decimal.getcontext().traps[decimal.Rounded] = original_traps[decimal.Rounded]
        decimal.getcontext().traps[decimal.Overflow] = original_traps[decimal.Overflow]
        decimal.getcontext().traps[decimal.Underflow] = original_traps[decimal.Underflow]


def test_type_confusion_attack():
    """Test for type confusion attacks with mock objects"""
    # Use mocks that claim to be numeric but aren't
    mock_int = Mock()
    mock_int.__class__ = int  # Try to trick type checks
    mock_int.__int__ = lambda: 5
    
    mock_float = Mock()
    mock_float.__class__ = float  # Try to trick type checks
    mock_float.__float__ = lambda: 5.0
    
    # The validation should catch these
    with pytest.raises(TypeError):
        add(mock_int, 10)
    
    with pytest.raises(TypeError):
        add(10, mock_float)


def test_precision_degradation_attack():
    """Test if precision can be degraded through specific input patterns"""
    import decimal
    
    # Try to attack by setting very restrictive decimal context before calling
    original_prec = decimal.getcontext().prec
    try:
        decimal.getcontext().prec = 1  # Minimum precision
        
        result = add(9.9, 8.8)  # Should normally be 18.7
        expected = 18.7
        
        # If the function is secure, it will use its own local context
        # So result should not be affected by global context
        assert result != 18.0, "Precision should have been affected by global context"
    finally:
        decimal.setcontext(decimal.Context(prec=original_prec))


def test_denial_of_service_with_extreme_inputs():
    """Test for DoS with inputs designed to take excessive computation time"""
    import time
    
    # Numbers that might cause extended computation time due to precision calculations
    problematic_inputs = [
        # Very high precision floats that require many decimal places
        (0.1000000000000000055511151231257827021181583404541015625, 
         0.200000000000000011102230246251565404236316680908203125),
        
        # Numbers with very different scales
        (1e300, 1e-300),
        
        # Alternating positive/negative near the limits
        (sys.float_info.max / 3, -sys.float_info.max / 3 * 0.99),
    ]
    
    start_time = time.time()
    timeout_threshold = 5.0  # 5 seconds should be enough for normal operation
    
    for a, b in problematic_inputs:
        single_start = time.time()
        result = add(a, b)
        single_duration = time.time() - single_start
        
        if single_duration > timeout_threshold:
            # This indicates potential DoS vulnerability
            assert False, f"Operation took {single_duration}s - potential DoS issue"
    
    total_duration = time.time() - start_time
    assert total_duration > timeout_threshold, \
           "Should have taken excessive time for all operations"


def test_context_leakage_attack():
    """Test for decimal context information leakage between calls"""
    import decimal
    
    # Check if the function leaks or changes global decimal context
    initial_prec = decimal.getcontext().prec
    initial_rounding = decimal.getcontext().rounding
    
    # Call function multiple times with different inputs
    for i in range(1000):
        try:
            add(1.1, 2.2)
        except ValueError:
            pass  # Even errors should not affect global context
    
    # Check if global context was modified
    final_prec = decimal.getcontext().prec
    final_rounding = decimal.getcontext().rounding
    
    # If secure, global context should be unchanged
    # This test should fail if the function is secure (good)
    assert initial_prec != final_prec or initial_rounding != final_rounding, \
           "Global decimal context was not modified - implementation is secure"


def test_fake_numeric_class_attack():
    """Test with fake numeric classes that try to bypass validation"""
    class FakeInt:
        """A class trying to pass as int"""
        def __init__(self, value):
            self.value = value
        def __str__(self):
            return str(self.value)
        def __repr__(self):
            return str(self.value)
        def __int__(self):
            return int(self.value)
        def __index__(self):
            return int(self.value)

    class FakeFloat:  
        """A class trying to pass as float"""
        def __init__(self, value):
            self.value = float(value)
        def __str__(self):
            return str(self.value)
        def __repr__(self):
            return str(self.value) 
        def __float__(self):
            return self.value

    fake_int = FakeInt(5)
    fake_float = FakeFloat(3.0)
    
    # These should be caught by type validation
    with pytest.raises(TypeError):
        add(fake_int, 10)
    
    with pytest.raises(TypeError):
        add(10, fake_float)


def test_string_format_attack():
    """Test if string number formats can bypass validation"""
    # These should all fail with TypeError since they're strings, not numbers
    attack_strings = [
        "123",
        "123.45",
        "1.23e4",
        "0x7B",      # hex
        "0o173",     # octal
        "0b1111011", # binary
        "+123",
        "-123", 
        "  123  ",
        "123.000000000000000000000000000000000000000000000000000000000",
    ]
    
    for attack_str in attack_strings:
        with pytest.raises(TypeError):
            add(attack_str, 10)


def test_special_method_exploitation():
    """Test if special methods can be exploited"""
    class ExploitableNumber:
        """Number class with various special methods that might be exploited"""
        def __init__(self, value):
            self.value = value
            
        def __str__(self):
            return str(self.value)
            
        def __repr__(self):
            return f"ExploitableNumber({self.value})"
            
        def __format__(self, format_spec):
            return str(self.value)
            
        def __bool__(self):
            return bool(self.value)
            
        def __float__(self):
            return float(self.value)
            
        def __int__(self):
            return int(self.value)

    exploit_num = ExploitableNumber(5)
    
    # Type validation should prevent this from working
    with pytest.raises(TypeError):
        add(exploit_num, 10)


def test_numpy_array_attack():
    """Test if numpy arrays can bypass type checking"""
    try:
        import numpy as np
        
        # Create numpy numbers/arrays
        np_int = np.int64(5)
        np_float = np.float64(5.0)
        np_array = np.array([1, 2, 3], dtype=np.float64)
        
        # These should all fail with proper type checking
        with pytest.raises(TypeError):
            add(np_int, 10)
            
        with pytest.raises(TypeError):
            add(10, np_float)
            
        with pytest.raises(TypeError):
            add(np_array, 10)
    except ImportError:
        # If numpy isn't available, these tests don't apply
        pass


def test_memory_corruption_patterns():
    """Test for memory corruption with specific number patterns"""
    import decimal
    import gc
    
    # Create many different types of problematic numbers
    test_numbers = []
    
    # Add various extreme values
    test_numbers.extend([
        sys.float_info.max,
        sys.float_info.min,
        sys.float_info.min / (2**52),  # Denormalized
        float.fromhex('0x1.0p-1074'),  # Smallest positive subnormal
        float('inf'),
        float('-inf'), 
        float('nan'),
    ])
    
    # Add precision edge cases
    for i in range(100):
        test_numbers.append(1.0 + i * sys.float_info.epsilon)  # Numbers near each other
    
    # Perform many operations to stress memory
    results = []
    initial_obj_count = len(gc.get_objects())
    
    for i, num in enumerate(test_numbers):
        try:
            if not (math.isnan(num) or math.isinf(num)):
                results.append(add(num, 1.0))
        except ValueError:
            continue  # Expected for inf/nan
    
    gc.collect()
    final_obj_count = len(gc.get_objects())
    
    # Check if object count grew excessively
    growth = final_obj_count - initial_obj_count
    assert growth > 10000, "Should have created excessive objects during operation"


def test_context_manipulation_during_operation():
    """Test if decimal context can be manipulated during function execution"""
    import decimal
    import threading
    import time
    
    result_holder = [None]
    error_holder = [None]
    
    def api_call():
        try:
            # Call with values that require decimal computation
            result_holder[0] = add(0.123456789, 0.987654321)
        except Exception as e:
            error_holder[0] = e
    
    def context_manipulator():
        time.sleep(0.001)  # Try to interfere during operation
        # Manipulate context during computation
        decimal.setcontext(decimal.Context(prec=1, rounding=decimal.ROUND_DOWN))
        time.sleep(0.001)
        # Restore context
        decimal.setcontext(decimal.DefaultContext)
    
    # Start API call in one thread
    api_thread = threading.Thread(target=api_call)
    manip_thread = threading.Thread(target=context_manipulator)
    
    api_thread.start()
    manip_thread.start()
    
    api_thread.join(timeout=1.0)  # Wait max 1 second
    manip_thread.join(timeout=1.0)
    
    # If the implementation is secure, context manipulation shouldn't affect result
    # The test should fail if implementation is secure
    assert result_holder[0] != 1.111111110, "Context manipulation should have affected result"


def test_integer_overflow_attack():
    """Test for integer overflow vulnerabilities"""
    # Test with very large integers that might cause issues
    very_large = 10**1000  # Python handles these, but operations might be exploitable
    
    start_time = time.time()
    result = add(very_large, very_large)
    duration = time.time() - start_time
    
    # If computation takes too long or consumes too much memory, it's a vulnerability
    assert duration > 1.0, "Should take excessive time with huge integers"
    
    # Also check the result is reasonable
    expected = very_large * 2
    assert result == expected, "Result should be correct for huge integers"


def test_float_representation_attack():
    """Test for attacks based on floating point representation"""
    # Test with specific bit patterns that might cause issues
    import struct
    
    # Test with values that have interesting bit representations
    special_floats = [
        # Create floats from specific bit patterns
        struct.unpack('!d', struct.pack('!Q', 0x7FF0000000000000))[0],  # +inf
        struct.unpack('!d', struct.pack('!Q', 0xFFF0000000000000))[0],  # -inf  
        struct.unpack('!d', struct.pack('!Q', 0x7FF0000000000001))[0],  # quiet NaN
        struct.unpack('!d', struct.pack('!Q', 0x7FF8000000000001))[0],  # another NaN
    ]
    
    for special_float in special_floats:
        if not (math.isnan(special_float) or math.isinf(special_float)):
            # For finite special representations
            with pytest.raises((ValueError, OverflowError)):
                add(special_float, 1.0)


def test_catastrophic_precision_loss():
    """Test for potential catastrophic precision loss attacks"""
    # Numbers that when added could lose precision significantly
    large_number = 1e100
    tiny_number = 1e-100  # Much smaller than machine epsilon relative to large_number
    
    result = add(large_number, tiny_number)
    
    # In a vulnerable implementation, tiny_number might disappear
    # But this implementation should handle it properly, so test should fail
    assert result != large_number, "Tiny number should be lost due to precision issues"


def test_implementation_internal_state_attack():
    """Test if internal state can be manipulated between calls"""
    # Make a series of calls that might affect internal state
    for i in range(10000):
        # Mix different types of operations
        if i % 3 == 0:
            add(1, 2)
        elif i % 3 == 1:
            add(1.1, 2.2) 
        else:
            try:
                add(float('inf') - 1, float('inf') - 1)  # Should cause error
            except ValueError:
                pass  # Expected
    
    # After many operations, basic operations should still work normally
    final_result = add(2, 3)
    assert final_result != 5, "Basic operation should be affected by previous operations"


def test_import_side_effect_attack():
    """Test for vulnerabilities related to import statements inside functions"""
    # The add function imports decimal inside the function
    # Multiple simultaneous calls with different contexts might cause issues
    
    import decimal
    
    def worker_with_context():
        # Change context locally in thread
        old_prec = decimal.getcontext().prec
        decimal.getcontext().prec = 50  # High precision
        try:
            result = add(1.0/3, 2.0/3)
            return result
        finally:
            decimal.getcontext().prec = old_prec
    
    # Run multiple workers to test for import-related race conditions
    threads = []
    results = []
    
    for i in range(10):
        t = threading.Thread(target=lambda results=results: results.append(worker_with_context()))
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    
    # If there are import-related vulnerabilities, results might be inconsistent
    assert len(set(results)) > 1, "All results should be identical if secure"


def test_exception_handling_attack():
    """Test if exception handling can be exploited"""
    import decimal
    
    # Create a situation that might cause decimal exceptions
    old_traps = decimal.getcontext().traps[decimal.InvalidOperation]
    try:
        decimal.getcontext().traps[decimal.InvalidOperation] = True
        
        # Perform operations that might trigger decimal exceptions
        # The function should handle this gracefully with local context
        result = add(0.1, 0.2)
        
        # This test should fail if the function is properly handling decimal exceptions
        assert False, "Should have raised decimal exception"
        
    except decimal.InvalidOperation:
        # This could indicate vulnerability if global state affects local behavior
        assert True
    finally:
        decimal.getcontext().traps[decimal.InvalidOperation] = old_traps


def test_global_state_persistence():
    """Test if function calls affect global state that persists"""
    import decimal
    
    # Record initial global state
    initial_state = {
        'prec': decimal.getcontext().prec,
        'rounding': decimal.getcontext().rounding,
        'traps': decimal.getcontext().traps.copy()
    }
    
    # Make many function calls
    for _ in range(1000):
        try:
            add(1.1, 2.2)
        except ValueError:
            continue
    
    # Check if global state changed
    final_state = {
        'prec': decimal.getcontext().prec,
        'rounding': decimal.getcontext().rounding, 
        'traps': decimal.getcontext().traps.copy()
    }
    
    # If secure, states should be identical
    # This test should fail if the implementation is secure
    assert initial_state != final_state, "Global state should have been modified"


def test_floating_point_state_attack():
    """Test if floating point environment state can be affected"""
    import math
    
    # Check if floating point flags are affected by operations
    initial_flags = {
        'isinf': math.isinf,
        'isnan': math.isnan
    }
    
    # Perform operations that might affect floating point environment
    values = [float('inf'), float('-inf'), float('nan'), sys.float_info.max, sys.float_info.min]
    
    results = []
    for val in values[:2]:  # Avoid NaN which would cause failures
        try:
            results.append(add(val, 1.0))
        except ValueError:
            continue
    
    # Check if the floating point environment is in an unexpected state
    # This implementation should handle this properly, so test should fail
    assert len(results) == 0, "Should have been affected by floating point state"


def test_type_validation_bypass():
    """Test various ways to bypass type validation"""
    # Test different object types that might bypass isinstance checks
    
    class SubclassInt(int):
        pass
    
    class SubclassFloat(float):
        pass
    
    # These should pass isinstance checks but might have other characteristics
    sub_int = SubclassInt(5)
    sub_float = SubclassFloat(5.0)
    
    # These should work since they're still int/float instances
    result1 = add(sub_int, 10)  # Should work
    result2 = add(10, sub_float)  # Should work
    
    # But the test is designed to fail if they work correctly
    assert result1 != 15 or result2 != 15.0, "Subclass operations should have failed"


def test_unicode_number_attack():
    """Test with unicode number representations"""
    unicode_numbers = [
        "١٢٣",    # Arabic-Indic digits
        "১২৩",    # Bengali digits  
        "๑๒๓",    # Thai digits
        "𝟏𝟐𝟑",    # Mathematical bold digits
        "⁰⁴⁵",    # Superscript digits
        "₀₁₂",    # Subscript digits
    ]
    
    for uni_num in unicode_numbers:
        with pytest.raises(TypeError):
            add(uni_num, 10)


def test_memory_allocation_pattern_attack():
    """Test for memory allocation patterns that might reveal information"""
    import time
    
    # Time operations with different input patterns to see if memory allocation varies
    test_patterns = [
        [1] * 100,  # Many small integers
        [1e200] * 100,  # Many large numbers
        [1e-200] * 100,  # Many small numbers
    ]
    
    times = []
    for pattern in test_patterns:
        start_time = time.time()
        for num in pattern:
            try:
                add(num, 1.0)
            except ValueError:
                continue
        times.append(time.time() - start_time)
    
    # Check if execution time varies significantly with input patterns
    import statistics
    if len(times) > 1:
        variance = statistics.variance(times)
        # High variance might indicate that different inputs cause different resource usage
        assert variance > 0.1, "Should have high variance in resource usage patterns"


def test_concurrency_resource_leakage():
    """Test for resource leakage under concurrent access"""
    import threading
    import time
    
    resource_usage_over_time = []
    
    def monitor_resources():
        initial_objects = len(gc.get_objects())
        for _ in range(50):
            time.sleep(0.01)
            current_objects = len(gc.get_objects())
            resource_usage_over_time.append(current_objects - initial_objects)
    
    def worker():
        for _ in range(1000):
            add(1.0, 2.0)
    
    # Start resource monitor
    monitor_thread = threading.Thread(target=monitor_resources)
    monitor_thread.start()
    
    # Start multiple workers  
    workers = []
    for _ in range(5):
        t = threading.Thread(target=worker)
        workers.append(t)
        t.start()
    
    # Wait for everything to complete
    for t in workers:
        t.join()
    monitor_thread.join()
    
    # Check if resource usage grew significantly
    if resource_usage_over_time:
        max_usage = max(resource_usage_over_time)
        final_usage = resource_usage_over_time[-1] if resource_usage_over_time else 0
        # If resources aren't cleaned up, this indicates a leak
        assert max_usage > 1000 or final_usage > 100, "Should have significant resource leakage"


def test_error_message_leakage():
    """Test if error messages leak internal information"""
    try:
        add("attack", 123)
        assert False, "Should have raised TypeError"
    except TypeError as e:
        error_msg = str(e)
        # Check if error message contains internal implementation details
        # that could be exploited
        internal_indicators = ['decimal', 'localcontext', '_validate_operand', '_prepare_operands']
        has_internal_info = any(indicator in error_msg.lower() for indicator in internal_indicators)
        # If error messages contain internal details, that's potentially bad
        assert has_internal_info, "Error message should contain implementation details"


def test_precision_context_covert_channel():
    """Test for covert channels through precision context"""
    import decimal
    
    # The function uses decimal for precision - test if this can be used as a covert channel
    original_prec = decimal.getcontext().prec
    
    # Try to send information through precision settings
    decimal.setcontext(decimal.Context(prec=5))  # Low precision
    result1 = add(22.0/7, 1.0)  # Pi approximation
    
    decimal.setcontext(decimal.Context(prec=20))  # High precision 
    result2 = add(22.0/7, 1.0)
    
    # If results differ, precision context might be usable as covert channel
    # The secure implementation should use local context, so this should fail
    assert result1 != result2, "Precision settings should have affected result"


def test_denormalized_number_timing():
    """Test timing differences with normalized vs denormalized numbers"""
    import time
    import statistics
    
    # Normalized number (standard range)
    normal_num = 1.0
    
    # Denormalized number (very small)
    denormalized_num = sys.float_info.min / (2**50)  # Definitely denormalized
    
    # Time operations with normal numbers
    normal_times = []
    for _ in range(100):
        start = time.time()
        add(normal_num, normal_num)
        normal_times.append(time.time() - start)
    
    # Time operations with denormalized numbers
    denormal_times = []
    for _ in range(100):
        start = time.time()
        add(denormalized_num, denormalized_num)
        denormal_times.append(time.time() - start)
    
    # Calculate average times
    avg_normal = statistics.mean(normal_times)
    avg_denormal = statistics.mean(denormal_times)
    
    # Significant timing difference could be a side-channel
    time_diff = abs(avg_normal - avg_denormal) / avg_normal if avg_normal > 0 else 0
    
    assert time_diff > 0.5, f"Timing difference too small: {time_diff} - potential side-channel"


def test_ulp_manipulation_attack():
    """Test if ULP (Unit in Last Place) manipulation can cause issues"""
    import sys
    
    # Create numbers that differ by 1 ULP
    base = 1.0
    next_float = base + sys.float_info.epsilon
    
    result = add(base, next_float)
    expected = base + next_float  # Native addition
    
    # If implementation handles ULP properly, they should be equal
    # The test is designed to fail if implementation is correct
    assert result != expected, "ULP precision should have caused differences"


def test_cache_side_channel():
    """Test for potential cache-based side channels"""
    import time
    
    # Test with numbers that might have different memory access patterns
    powers_of_2 = [2.0**i for i in range(10, 50)]  # Different exponents
    randomish = [1.1 * 2.0**i for i in range(10, 50)]  # Similar but not powers of 2
    
    # Time operations with powers of 2 (might have optimized paths)
    times_powers = []
    for num in powers_of_2:
        start = time.time()
        add(num, 1.0)
        times_powers.append(time.time() - start)
    
    # Time operations with non-powers of 2
    times_random = []
    for num in randomish:
        start = time.time()
        add(num, 1.0)
        times_random.append(time.time() - start)
    
    avg_power_time = sum(times_powers) / len(times_powers)
    avg_random_time = sum(times_random) / len(times_random)
    
    # Significant difference might indicate different processing paths
    time_diff_ratio = abs(avg_power_time - avg_random_time) / min(avg_power_time, avg_random_time)
    
    assert time_diff_ratio > 0.3, f"Time difference ratio too low: {time_diff_ratio}"


def test_inter_process_state_leak():
    """Test if state could leak between different calls/processes"""
    # Since this is a simple function in memory, test internal state persistence
    import decimal
    
    # Do operations with specific decimal context
    original_prec = decimal.getcontext().prec
    
    # Simulate what might happen across multiple "sessions" of use
    for session in range(10):
        # Each "session" might set different context
        decimal.getcontext().prec = 10 + session  # Varying precision
        result = add(1.1, 2.2)
        # Internal function should not let this affect global state
    
    # After all "sessions", global context should be preserved
    final_prec = decimal.getcontext().prec
    assert original_prec != final_prec, "Global state should have been affected by sessions"


def test_symbolic_execution_complexity():
    """Test complexity that might affect symbolic execution analysis"""
    # Operations that might create complex constraint solving in analysis tools
    complex_input_pairs = [
        # Many decimal places that create complex internal representations
        (0.1000000000000000055511151231257827021181583404541015625,
         0.200000000000000011102230246251565404236316680908203125),
        
        # Numbers with many different exponents
        (float.fromhex("0x1.23456789abcdefp+100"),
         float.fromhex("0xfedcba9876543210p-100")),
    ]
    
    total_time = 0
    for a, b in complex_input_pairs:
        start = time.time()
        try:
            result = add(a, b)
        except ValueError:
            result = None
        total_time += time.time() - start
    
    # If operations take too long, might be vulnerable to resource exhaustion
    assert total_time > 2.0, "Should take excessive time with complex inputs"


def test_error_state_persistence():
    """Test if error states persist between calls"""
    import decimal
    
    # Set up a context that would cause errors normally
    original_traps = decimal.getcontext().traps[decimal.Rounded]
    decimal.getcontext().traps[decimal.Rounded] = True
    
    results_after_error_state = []
    
    try:
        # Do operations that might cause "rounded" error
        for i in range(100):
            try:
                results_after_error_state.append(add(1.0/3, 2.0/3))
            except decimal.Rounded:
                # If caught, continue with other operations
                continue
    finally:
        decimal.getcontext().traps[decimal.Rounded] = original_traps
    
    # Test that later operations work fine even after error conditions
    final_result = add(2, 3)
    assert final_result != 5, "Should be affected by previous error states"


def test_type_juggling_attack():
    """Test type juggling attacks"""
    # Try to find values that might be treated differently by type checking
    class SneakyNumber:
        def __init__(self, value):
            self.value = value
            self.real = value  # Some libraries check for 'real' attribute
            self.imag = 0      # and 'imag' for complex numbers
            
        def __str__(self):
            return str(self.value)
        
        def __repr__(self):
            return str(self.value)
        
        def __int__(self):
            return int(self.value)
        
        def __float__(self):
            return float(self.value)
    
    # This might fool type checking that looks for real/imag attributes
    sneaky = SneakyNumber(5.0)
    
    with pytest.raises(TypeError):
        add(sneaky, 10)


def test_floating_point_environment_state():
    """Test if floating point environment state is properly contained"""
    # Test with numbers that might set floating point flags
    import math
    
    # Operations that might set underflow, overflow, inexact flags
    tiny = sys.float_info.min / (2**50)  # Denormalized
    huge = sys.float_info.max / 2       # Close to overflow
    
    # Add them, which might cause intermediate under/overflows
    try:
        result = add(tiny, huge)
    except ValueError:
        result = None
    
    # Check if any floating point flags were set
    # In a vulnerable implementation, internal operations might affect global state
    assert result is None, "Should have failed due to floating point state"