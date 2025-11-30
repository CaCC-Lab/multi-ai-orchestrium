import time
import threading
from multiprocessing import Pool
import os

def cpu_intensive_task(n):
    """
    A simple CPU-intensive function that calculates the sum of squares
    up to n, which can be parallelized effectively.
    """
    result = 0
    for i in range(n):
        result += i * i
    return result

def sequential_execution(n, num_tasks):
    """Run the CPU-intensive task sequentially."""
    start_time = time.time()
    results = []
    
    for i in range(num_tasks):
        result = cpu_intensive_task(n)
        results.append(result)
    
    end_time = time.time()
    execution_time = end_time - start_time
    return results, execution_time

def parallel_execution_threading(n, num_tasks):
    """Run the CPU-intensive task using threading."""
    start_time = time.time()
    threads = []
    results = [None] * num_tasks  # Pre-allocate results list
    
    def worker(task_id):
        results[task_id] = cpu_intensive_task(n)
    
    # Create and start threads
    for i in range(num_tasks):
        thread = threading.Thread(target=worker, args=(i,))
        threads.append(thread)
        thread.start()
    
    # Wait for all threads to complete
    for thread in threads:
        thread.join()
    
    end_time = time.time()
    execution_time = end_time - start_time
    return results, execution_time

def parallel_execution_multiprocessing(n, num_tasks):
    """Run the CPU-intensive task using multiprocessing."""
    start_time = time.time()
    
    # Create a list of arguments for the function
    args = [n] * num_tasks
    
    with Pool(processes=os.cpu_count()) as pool:
        results = pool.map(cpu_intensive_task, args)
    
    end_time = time.time()
    execution_time = end_time - start_time
    return results, execution_time

def main():
    # Parameters for the test
    task_size = 500000  # Size of each task (increased for better demonstration)
    num_tasks = 4       # Number of tasks to run
    
    print(f"Running parallel processing test with {num_tasks} tasks of size {task_size}")
    print(f"Number of CPU cores: {os.cpu_count()}")
    
    # Sequential execution
    print("\n1. Sequential Execution:")
    seq_results, seq_time = sequential_execution(task_size, num_tasks)
    print(f"   Execution time: {seq_time:.4f} seconds")
    print(f"   First few results: {seq_results[:3]}")
    
    # Threading-based parallel execution
    print("\n2. Threading-based Parallel Execution:")
    thread_results, thread_time = parallel_execution_threading(task_size, num_tasks)
    print(f"   Execution time: {thread_time:.4f} seconds")
    print(f"   Speedup vs sequential: {seq_time / thread_time:.2f}x")
    print(f"   First few results: {thread_results[:3]}")
    
    # Multiprocessing-based parallel execution
    print("\n3. Multiprocessing-based Parallel Execution:")
    mp_results, mp_time = parallel_execution_multiprocessing(task_size, num_tasks)
    print(f"   Execution time: {mp_time:.4f} seconds")
    print(f"   Speedup vs sequential: {seq_time / mp_time:.2f}x")
    print(f"   First few results: {mp_results[:3]}")
    
    # Validate that all methods produce the same results
    results_match = (seq_results == thread_results) and (seq_results == mp_results)
    print(f"\n4. Results validation: {results_match}")
    
    if results_match:
        print("   All execution methods produced identical results ✓")
    else:
        print("   Warning: Execution methods produced different results ✗")

if __name__ == "__main__":
    main()