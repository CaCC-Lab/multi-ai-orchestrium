# Simple Addition and Subtraction Calculator

This is a minimal calculator implementation that supports only addition and subtraction operations. It was created as a simple, focused implementation for basic mathematical operations.

## Features

- Addition operation (`add(a, b)`)
- Subtraction operation (`subtract(a, b)`)
- Input validation to ensure operands are numbers
- Error handling for invalid inputs

## Files

- `simple_add_subtract_calc.py` - Core calculator implementation
- `cli_add_subtract_calc.py` - Command-line interface
- `test_simple_calc.py` - Tests for the calculator

## Usage

### Basic Usage

```python
from simple_add_subtract_calc import SimpleAddSubtractCalculator

calc = SimpleAddSubtractCalculator()
result = calc.add(5, 3)  # Returns 8
result = calc.subtract(10, 4)  # Returns 6
```

### Command Line Interface

Run the CLI version:

```bash
python cli_add_subtract_calc.py
```

This will start an interactive session where you can select operations and enter numbers.

## Requirements

- Python 3.6 or higher

## Testing

Run the tests with:

```bash
python test_simple_calc.py
```