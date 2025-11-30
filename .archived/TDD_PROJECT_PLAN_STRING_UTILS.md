# TDD Project Plan: Simple String Processing Utility

## 1. Project Overview
**Goal**: Create a robust string processing utility class (`StringUtils`) using Test-Driven Development (TDD).
**Context**: Balanced approach (Structured yet simple).
**Language**: Python
**Testing Framework**: `pytest`

## 2. Scope & Features
We will implement a class `StringUtils` with the following static methods:
1.  **`reverse(text)`**: Reverses a given string.
2.  **`to_title_case(text)`**: Capitalizes the first letter of every word (handling multiple spaces).
3.  **`truncate(text, length, ellipsis)`**: Truncates a string to a specific length, adding an ellipsis if needed.
4.  **`is_palindrome(text)`**: Checks if the string reads the same forwards and backwards (ignoring case and non-alphanumeric characters).

## 3. Implementation Plan (TDD Cycles)

### Cycle 1: Project Setup & Basic Reversal
*   **Goal**: Establish file structure and implement simple reversal.
*   **Files**: `src/string_utils.py`, `tests/test_string_utils.py`
*   **Test Cases**:
    *   `test_reverse_normal`: Input "hello" -> Returns "olleh"
    *   `test_reverse_empty`: Input "" -> Returns ""
    *   `test_reverse_none`: Input `None` -> Raises `ValueError` or returns "" (Decision: Return "")

### Cycle 2: Title Case Logic
*   **Goal**: Implement smart capitalization.
*   **Test Cases**:
    *   `test_title_case_single_word`: Input "hello" -> "Hello"
    *   `test_title_case_multiple_words`: Input "hello world" -> "Hello World"
    *   `test_title_case_mixed`: Input "hElLo wORlD" -> "Hello World"
    *   `test_title_case_extra_spaces`: Input "  hello   world  " -> "  Hello   World  " (Preserve whitespace)

### Cycle 3: Truncation (Boundary Testing)
*   **Goal**: Handle string length boundaries safely.
*   **Test Cases**:
    *   `test_truncate_short`: Input "Hello", length 10 -> "Hello" (No change)
    *   `test_truncate_exact`: Input "Hello", length 5 -> "Hello"
    *   `test_truncate_long`: Input "Hello World", length 5 -> "Hello..."
    *   `test_truncate_custom_ellipsis`: Input "Hello World", length 5, ellipsis="." -> "Hello."

### Cycle 4: Palindrome (Logic Composition)
*   **Goal**: Complex logic involving sanitization.
*   **Test Cases**:
    *   `test_palindrome_simple`: Input "racecar" -> True
    *   `test_palindrome_case`: Input "RaceCar" -> True
    *   `test_palindrome_phrase`: Input "A man, a plan, a canal: Panama" -> True (Requires stripping punctuation/spaces)
    *   `test_palindrome_false`: Input "hello" -> False

## 4. Execution Steps

1.  **Create Test File**: Create `tests/test_string_utils.py` with the first failing test.
2.  **Run Test (Red)**: Verify failure.
3.  **Implement Code**: Create `src/string_utils.py` and write minimum code to pass.
4.  **Run Test (Green)**: Verify success.
5.  **Refactor**: Clean up code, add type hints (`str`), add docstrings.
6.  **Repeat**: Move to the next test case.

## 5. Validation
Run the full suite:
```bash
pytest tests/test_string_utils.py -v
```
