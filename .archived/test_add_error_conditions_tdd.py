"""
TDD Tests for the add function - Error Conditions

This test file covers error conditions for the add function following TDD principles.
"""
import pytest
from src.utils.calculator import add


def test_add_with_boolean_first_operand():
    """Test that adding with a boolean as first operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add(True, 5)
    
    assert "bool" in str(exc_info.value)


def test_add_with_boolean_second_operand():
    """Test that adding with a boolean as second operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add(5, False)
    
    assert "bool" in str(exc_info.value)


def test_add_with_boolean_both_operands():
    """Test that adding with booleans as both operands raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add(True, False)
    
    assert "bool" in str(exc_info.value)


def test_add_with_string_first_operand():
    """Test that adding with a string as first operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add("5", 3)
    
    assert "str" in str(exc_info.value)


def test_add_with_string_second_operand():
    """Test that adding with a string as second operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add(5, "3")
    
    assert "str" in str(exc_info.value)


def test_add_with_string_both_operands():
    """Test that adding with strings as both operands raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add("5", "3")
    
    assert "str" in str(exc_info.value)


def test_add_with_none_first_operand():
    """Test that adding with None as first operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add(None, 5)
    
    assert "NoneType" in str(exc_info.value)


def test_add_with_none_second_operand():
    """Test that adding with None as second operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add(5, None)
    
    assert "NoneType" in str(exc_info.value)


def test_add_with_list_first_operand():
    """Test that adding with a list as first operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add([1, 2], 5)
    
    assert "list" in str(exc_info.value)


def test_add_with_list_second_operand():
    """Test that adding with a list as second operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add(5, [1, 2])
    
    assert "list" in str(exc_info.value)


def test_add_with_dict_first_operand():
    """Test that adding with a dict as first operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add({"a": 1}, 5)
    
    assert "dict" in str(exc_info.value)


def test_add_with_dict_second_operand():
    """Test that adding with a dict as second operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add(5, {"b": 2})
    
    assert "dict" in str(exc_info.value)


def test_add_with_set_first_operand():
    """Test that adding with a set as first operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add({1, 2}, 5)
    
    assert "set" in str(exc_info.value)


def test_add_with_set_second_operand():
    """Test that adding with a set as second operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add(5, {3, 4})
    
    assert "set" in str(exc_info.value)


def test_add_with_complex_first_operand():
    """Test that adding with a complex number as first operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add(1+2j, 5)
    
    assert "complex" in str(exc_info.value)


def test_add_with_complex_second_operand():
    """Test that adding with a complex number as second operand raises TypeError"""
    with pytest.raises(TypeError) as exc_info:
        add(5, 3+4j)
    
    assert "complex" in str(exc_info.value)


def test_add_with_function_first_operand():
    """Test that adding with a function as first operand raises TypeError"""
    def dummy_func():
        return 5
    
    with pytest.raises(TypeError) as exc_info:
        add(dummy_func, 5)
    
    assert "function" in str(exc_info.value)


def test_add_with_function_second_operand():
    """Test that adding with a function as second operand raises TypeError"""
    def dummy_func():
        return 5
    
    with pytest.raises(TypeError) as exc_info:
        add(5, dummy_func)
    
    assert "function" in str(exc_info.value)


def test_add_with_object_first_operand():
    """Test that adding with a generic object as first operand raises TypeError"""
    class DummyClass:
        pass
    
    obj = DummyClass()
    with pytest.raises(TypeError) as exc_info:
        add(obj, 5)
    
    assert "DummyClass" in str(exc_info.value) or "object" in str(exc_info.value)


def test_add_with_object_second_operand():
    """Test that adding with a generic object as second operand raises TypeError"""
    class DummyClass:
        pass
    
    obj = DummyClass()
    with pytest.raises(TypeError) as exc_info:
        add(5, obj)
    
    assert "DummyClass" in str(exc_info.value) or "object" in str(exc_info.value)


def test_add_with_unsupported_type():
    """Test that adding with unsupported types raises TypeError"""
    with pytest.raises(TypeError):
        add(slice(1, 5, 2), 10)  # slice is an example of an unsupported type


def test_add_with_float_nan():
    """Test that adding with NaN (Not a Number) raises ValueError"""
    with pytest.raises(ValueError) as exc_info:
        add(float('nan'), 5)
    
    assert "finite" in str(exc_info.value)


def test_add_with_float_inf():
    """Test that adding with infinity raises ValueError"""
    with pytest.raises(ValueError) as exc_info:
        add(float('inf'), 5)
    
    assert "finite" in str(exc_info.value)


def test_add_with_float_neg_inf():
    """Test that adding with negative infinity raises ValueError"""
    with pytest.raises(ValueError) as exc_info:
        add(float('-inf'), 5)
    
    assert "finite" in str(exc_info.value)