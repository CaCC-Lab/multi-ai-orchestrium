# TDD Project Plan: Simple Calculator (Add/Subtract)

This document outlines the Test-Driven Development (TDD) plan for implementing a simple calculator with addition and subtraction capabilities.

## 1. Project Overview
**Goal**: Create a robust, tested calculator module supporting basic arithmetic operations (Add, Subtract).
**Methodology**: Strict TDD (Red-Green-Refactor cycle).
**Context**: "Balanced planning" - ensuring code quality, type safety, and documentation.

## 2. Requirements
1.  **Addition**: Calculate the sum of two numbers.
2.  **Subtraction**: Calculate the difference between two numbers.
3.  **Type Safety**: Ensure inputs are numbers (int or float). Raise appropriate errors for invalid inputs.
4.  **Precision**: Handle floating-point arithmetic correctly.

## 3. Technical Stack
-   **Language**: Python
-   **Testing Framework**: `pytest` (standard for this repository)
-   **Type Checking**: `mypy` (via type hints)

## 4. TDD Execution Plan

### Phase 1: Project Setup 🟢
-   [ ] Create project directory structure (if not exists).
-   [ ] Create empty module `src/calculator_tdd.py`.
-   [ ] Create empty test file `tests/test_calculator_tdd.py`.
-   [ ] Configure `pytest`.

### Phase 2: Addition Feature (Iterative TDD) 🟡
**Cycle 1: Basic Addition**
1.  **Red**: Write test for adding two positive integers (e.g., `add(2, 3) == 5`).
2.  **Green**: Implement minimal `add` function.
3.  **Refactor**: Clean up code.

**Cycle 2: Negative Numbers & Zero**
1.  **Red**: Write test for adding negative numbers and zero.
2.  **Green**: Update `add` function if needed (likely works by default).
3.  **Refactor**: Ensure readability.

**Cycle 3: Floating Point Numbers**
1.  **Red**: Write test for adding floats (e.g., `0.1 + 0.2`).
2.  **Green**: Handle float precision if necessary (standard float addition usually suffices for simple cases, but `math.isclose` is needed for tests).
3.  **Refactor**: Use `math.isclose` in tests.

### Phase 3: Subtraction Feature (Iterative TDD) 🟡
**Cycle 1: Basic Subtraction**
1.  **Red**: Write test for subtracting two integers (e.g., `subtract(5, 3) == 2`).
2.  **Green**: Implement minimal `subtract` function.
3.  **Refactor**: Clean up.

**Cycle 2: Negative Results**
1.  **Red**: Write test for subtraction resulting in negative numbers.
2.  **Green**: Verify implementation.

### Phase 4: Input Validation & Error Handling 🔴
**Cycle 1: Non-numeric Input**
1.  **Red**: Write test passing strings to `add` (e.g., `add("1", 2)`). Expect `TypeError`.
2.  **Green**: Add `isinstance` checks to raise `TypeError` for non-numeric inputs.
3.  **Refactor**: Extract validation logic if reusable.

## 5. File Structure
```
.
├── src/
│   └── calculator_tdd.py
├── tests/
│   └── test_calculator_tdd.py
└── TDD_PROJECT_PLAN_SIMPLE_CALCULATOR.md
```

## 6. Verification Steps
Run the following command to verify all requirements:
```bash
pytest tests/test_calculator_tdd.py -v
```
