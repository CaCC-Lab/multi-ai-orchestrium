#!/usr/bin/env python3
"""
Simple Parallel Processing Test
This script demonstrates parallel processing using Python's multiprocessing module.
"""

import time
import multiprocessing
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import os


def cpu_intensive_task(n):
    """
    A CPU-intensive function that calculates the sum of squares up to n
    This will be our test function that can benefit from parallel processing
    """
    print(f"Processing task {n} on process ID {os.getpid()}")
    result = sum(i * i for i in range(n))
    return result


def io_intensive_task(name, delay):
    """
    An I/O-intensive function that simulates work with a delay
    """
    print(f"Starting I/O task {name} on process ID {os.getpid()}")
    time.sleep(delay)
    return f"Task {name} completed after {delay}s delay"


def simple_calculation(n):
    """
    A simple calculation function for testing
    """
    print(f"Calculating for {n} on process ID {os.getpid()}")
    # Simulate some work
    total = 0
    for i in range(n * 1000):
        total += i
    return total


def run_with_process_pool():
    """Test parallel processing using ProcessPoolExecutor"""
    print("\n--- Testing with ProcessPoolExecutor ---")
    numbers = [10000, 15000, 20000, 25000, 30000]

    # Using ProcessPoolExecutor for parallel execution
    start_time = time.time()
    with ProcessPoolExecutor() as executor:
        results = list(executor.map(simple_calculation, numbers))
    end_time = time.time()

    print(f"ProcessPool results: {results}")
    print(f"ProcessPool execution time: {end_time - start_time:.4f} seconds")
    return end_time - start_time


def run_with_thread_pool():
    """Test parallel processing using ThreadPoolExecutor"""
    print("\n--- Testing with ThreadPoolExecutor ---")
    numbers = [10000, 15000, 20000, 25000, 30000]

    # Using ThreadPoolExecutor for parallel execution
    start_time = time.time()
    with ThreadPoolExecutor() as executor:
        results = list(executor.map(simple_calculation, numbers))
    end_time = time.time()

    print(f"ThreadPool results: {results}")
    print(f"ThreadPool execution time: {end_time - start_time:.4f} seconds")
    return end_time - start_time


def run_sequentially():
    """Run the same tasks sequentially for comparison"""
    print("\n--- Testing Sequential Execution ---")
    numbers = [10000, 15000, 20000, 25000, 30000]

    start_time = time.time()
    results = [simple_calculation(n) for n in numbers]
    end_time = time.time()

    print(f"Sequential results: {results}")
    print(f"Sequential execution time: {end_time - start_time:.4f} seconds")
    return end_time - start_time


def run_multiprocessing_raw():
    """Test using raw multiprocessing.Pool"""
    print("\n--- Testing with Raw Multiprocessing Pool ---")
    numbers = [10000, 15000, 20000, 25000, 30000]

    start_time = time.time()
    with multiprocessing.Pool() as pool:
        results = pool.map(simple_calculation, numbers)
    end_time = time.time()

    print(f"Multiprocessing Pool results: {results}")
    print(f"Multiprocessing Pool execution time: {end_time - start_time:.4f} seconds")
    return end_time - start_time


def main():
    """Main function to run all tests"""
    print("Starting Simple Parallel Processing Test")
    print(f"Available CPU cores: {multiprocessing.cpu_count()}")

    # Run all tests
    sequential_time = run_sequentially()
    process_pool_time = run_with_process_pool()
    thread_pool_time = run_with_thread_pool()
    multiprocessing_time = run_multiprocessing_raw()

    print("\n--- Performance Comparison ---")
    print(f"Sequential execution:     {sequential_time:.4f}s")
    print(f"ProcessPool execution:    {process_pool_time:.4f}s")
    print(f"ThreadPool execution:     {thread_pool_time:.4f}s")
    print(f"Multiprocessing Pool:     {multiprocessing_time:.4f}s")

    # Compare performance
    if process_pool_time < sequential_time:
        speedup = sequential_time / process_pool_time
        print(f"\nProcessPool achieved {speedup:.2f}x speedup over sequential execution!")
    else:
        slowdown = process_pool_time / sequential_time
        print(f"\nProcessPool was {slowdown:.2f}x slower than sequential execution (overhead cost)")

    if multiprocessing_time < sequential_time:
        speedup = sequential_time / multiprocessing_time
        print(f"Multiprocessing Pool achieved {speedup:.2f}x speedup over sequential execution!")
    else:
        slowdown = multiprocessing_time / sequential_time
        print(f"Multiprocessing Pool was {slowdown:.2f}x slower than sequential execution (overhead cost)")


if __name__ == "__main__":
    main()