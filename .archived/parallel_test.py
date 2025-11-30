import time
import concurrent.futures
from multiprocessing import cpu_count
import sys


def cpu_intensive_task(n):
    """
    A simple CPU-intensive task that calculates the sum of squares up to n
    """
    result = 0
    for i in range(n):
        result += i * i
    return result


def io_intensive_task(n):
    """
    A simple I/O-intensive task that simulates some waiting time
    """
    time.sleep(0.1)  # Simulate I/O operation
    return n * n


def sequential_execution(func, data_list):
    """
    Execute tasks sequentially
    """
    start_time = time.time()
    results = []
    for item in data_list:
        result = func(item)
        results.append(result)
    end_time = time.time()
    return results, end_time - start_time


def parallel_execution(func, data_list, max_workers=None):
    """
    Execute tasks in parallel using ThreadPoolExecutor or ProcessPoolExecutor
    """
    if max_workers is None:
        max_workers = min(len(data_list), cpu_count())
    
    start_time = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(func, data_list))
    end_time = time.time()
    return results, end_time - start_time


def parallel_execution_processes(func, data_list, max_workers=None):
    """
    Execute tasks in parallel using ProcessPoolExecutor
    """
    if max_workers is None:
        max_workers = min(len(data_list), cpu_count())
    
    start_time = time.time()
    with concurrent.futures.ProcessPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(func, data_list))
    end_time = time.time()
    return results, end_time - start_time


def main():
    print("Simple Parallel Processing Test")
    print("=" * 40)
    
    # Create test data
    cpu_data = [100000] * 4  # CPU-intensive tasks
    io_data = list(range(10))  # I/O-intensive tasks
    
    print(f"CPU cores available: {cpu_count()}")
    print(f"CPU data: {len(cpu_data)} tasks of size 100000")
    print(f"I/O data: {len(io_data)} tasks")
    print()
    
    # Test CPU-intensive tasks
    print("Testing CPU-intensive tasks...")
    
    # Sequential execution
    print("Sequential execution (CPU-intensive):", end=" ")
    seq_results, seq_time = sequential_execution(cpu_intensive_task, cpu_data)
    print(f"{seq_time:.4f} seconds")
    
    # Parallel execution with threads
    print("Parallel execution with threads (CPU-intensive):", end=" ")
    par_results, par_time = parallel_execution(cpu_intensive_task, cpu_data)
    print(f"{par_time:.4f} seconds")
    
    # Parallel execution with processes
    print("Parallel execution with processes (CPU-intensive):", end=" ")
    par_proc_results, par_proc_time = parallel_execution_processes(cpu_intensive_task, cpu_data)
    print(f"{par_proc_time:.4f} seconds")
    
    print(f"Thread-based speedup: {seq_time/par_time:.2f}x")
    print(f"Process-based speedup: {seq_time/par_proc_time:.2f}x")
    print()
    
    # Test I/O-intensive tasks
    print("Testing I/O-intensive tasks...")
    
    # Sequential execution
    print("Sequential execution (I/O-intensive):", end=" ")
    seq_io_results, seq_io_time = sequential_execution(io_intensive_task, io_data)
    print(f"{seq_io_time:.4f} seconds")
    
    # Parallel execution with threads
    print("Parallel execution with threads (I/O-intensive):", end=" ")
    par_io_results, par_io_time = parallel_execution(io_intensive_task, io_data)
    print(f"{par_io_time:.4f} seconds")
    
    # Parallel execution with processes
    print("Parallel execution with processes (I/O-intensive):", end=" ")
    par_io_proc_results, par_io_proc_time = parallel_execution_processes(io_intensive_task, io_data)
    print(f"{par_io_proc_time:.4f} seconds")
    
    print(f"Thread-based I/O speedup: {seq_io_time/par_io_time:.2f}x")
    print(f"Process-based I/O speedup: {seq_io_time/par_io_proc_time:.2f}x")
    print()
    
    # Test different numbers of workers
    print("Testing with different numbers of worker threads:")
    test_data = [100000] * 8
    for num_workers in [1, 2, 4, 8]:
        _, exec_time = parallel_execution(io_intensive_task, test_data, max_workers=num_workers)
        print(f"With {num_workers} worker threads: {exec_time:.4f} seconds")


if __name__ == "__main__":
    main()