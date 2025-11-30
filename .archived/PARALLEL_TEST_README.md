# Simple Parallel Processing Test

This project contains a simple parallel processing test that demonstrates the differences between sequential and parallel execution using Python's `concurrent.futures` module.

## Overview

The script compares three execution methods:
1. Sequential execution
2. Parallel execution using ThreadPoolExecutor
3. Parallel execution using ProcessPoolExecutor

## Test Functions

Two types of tasks are tested:

1. **CPU-intensive task**: Calculates the sum of squares up to n
2. **I/O-intensive task**: Simulates I/O operations with time.sleep(0.1)

## Key Features

- Compares execution times between sequential and parallel approaches
- Tests both thread-based and process-based parallelism
- Demonstrates performance differences for CPU vs I/O intensive tasks
- Tests with different numbers of worker threads

## Expected Results

- For CPU-intensive tasks: Process-based parallelism should be more efficient due to Python's GIL
- For I/O-intensive tasks: Thread-based parallelism should provide significant speedups
- The script demonstrates Amdahl's law by testing with different numbers of workers

## Running the Test

```bash
python parallel_test.py
```

## Sample Output

The program will show execution times for each method and calculate the speedup ratios. For I/O-intensive tasks, you should see significant speedups with parallel execution, while for CPU-intensive tasks the results may vary depending on the Python implementation and system configuration.

## Key Learnings

1. **CPU-bound tasks**: Use ProcessPoolExecutor for CPU-intensive operations to bypass Python's GIL limitations
2. **I/O-bound tasks**: ThreadPoolExecutor works well for I/O-bound operations
3. **Thread vs Process overhead**: Creating processes has more overhead than threads, so for small tasks, threads might be faster
4. **Scalability**: The script shows how performance scales with the number of worker threads for I/O-bound tasks