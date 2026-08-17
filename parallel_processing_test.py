import time
import multiprocessing
from threading import Thread
import concurrent.futures


def cpu_intensive_task(n):
    """
    A simple CPU-intensive task that calculates the sum of squares up to n
    """
    result = 0
    for i in range(n):
        result += i * i
    return result


def sequential_processing(numbers):
    """
    Process numbers sequentially
    """
    start_time = time.time()
    results = []
    for n in numbers:
        result = cpu_intensive_task(n)
        results.append(result)
    end_time = time.time()
    return results, end_time - start_time


def multiprocessing_processing(numbers, num_processes=None):
    """
    Process numbers using multiprocessing
    """
    if num_processes is None:
        num_processes = min(len(numbers), multiprocessing.cpu_count())
    
    start_time = time.time()
    with multiprocessing.Pool(processes=num_processes) as pool:
        results = pool.map(cpu_intensive_task, numbers)
    end_time = time.time()
    return results, end_time - start_time


def threading_processing(numbers):
    """
    Process numbers using threading
    """
    start_time = time.time()
    results = [None] * len(numbers)
    
    def worker(index, n):
        results[index] = cpu_intensive_task(n)
    
    threads = []
    for i, n in enumerate(numbers):
        thread = Thread(target=worker, args=(i, n))
        threads.append(thread)
        thread.start()
    
    for thread in threads:
        thread.join()
    
    end_time = time.time()
    return results, end_time - start_time


def concurrent_futures_processing(numbers):
    """
    Process numbers using concurrent.futures with ThreadPoolExecutor
    """
    start_time = time.time()
    results = []
    
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = [executor.submit(cpu_intensive_task, n) for n in numbers]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
    
    end_time = time.time()
    return results, end_time - start_time


def concurrent_futures_multiprocessing(numbers):
    """
    Process numbers using concurrent.futures with ProcessPoolExecutor
    """
    start_time = time.time()
    
    with concurrent.futures.ProcessPoolExecutor() as executor:
        results = list(executor.map(cpu_intensive_task, numbers))
    
    end_time = time.time()
    return results, end_time - start_time


def main():
    # Define test data - a list of numbers to process
    numbers = [500000, 600000, 700000, 800000, 900000, 1000000]
    
    print("Parallel Processing Test")
    print(f"Test data: {numbers}")
    print("=" * 50)
    
    # Sequential processing
    print("\n1. Sequential Processing:")
    seq_results, seq_time = sequential_processing(numbers)
    print(f"   Time taken: {seq_time:.4f} seconds")
    print(f"   Results: {seq_results[:3]}... (showing first 3)")
    
    # Multiprocessing
    print("\n2. Multiprocessing:")
    mp_results, mp_time = multiprocessing_processing(numbers)
    print(f"   Time taken: {mp_time:.4f} seconds")
    print(f"   Speedup: {seq_time / mp_time:.2f}x")
    print(f"   Results: {mp_results[:3]}... (showing first 3)")
    
    # Threading (for comparison - note that threading won't help with CPU-bound tasks in Python)
    print("\n3. Threading (CPU-bound task):")
    thread_results, thread_time = threading_processing(numbers)
    print(f"   Time taken: {thread_time:.4f} seconds")
    print(f"   Speedup: {seq_time / thread_time:.2f}x")
    print(f"   Results: {thread_results[:3]}... (showing first 3)")
    
    # Concurrent futures with ThreadPoolExecutor
    print("\n4. Concurrent Futures (ThreadPoolExecutor):")
    cf_thread_results, cf_thread_time = concurrent_futures_processing(numbers)
    print(f"   Time taken: {cf_thread_time:.4f} seconds")
    print(f"   Speedup: {seq_time / cf_thread_time:.2f}x")
    print(f"   Results: {sorted(cf_thread_results)[:3]}... (showing first 3)")
    
    # Concurrent futures with ProcessPoolExecutor
    print("\n5. Concurrent Futures (ProcessPoolExecutor):")
    cf_proc_results, cf_proc_time = concurrent_futures_multiprocessing(numbers)
    print(f"   Time taken: {cf_proc_time:.4f} seconds")
    print(f"   Speedup: {seq_time / cf_proc_time:.2f}x")
    print(f"   Results: {cf_proc_results[:3]}... (showing first 3)")
    
    print("\n" + "=" * 50)
    print("Summary:")
    print(f"Sequential:     {seq_time:.4f}s")
    print(f"Multiprocessing: {mp_time:.4f}s ({seq_time / mp_time:.2f}x faster)")
    print(f"Threading:      {thread_time:.4f}s ({seq_time / thread_time:.2f}x faster)")
    print(f"ConcurrentF-T:  {cf_thread_time:.4f}s ({seq_time / cf_thread_time:.2f}x faster)")
    print(f"ConcurrentF-P:  {cf_proc_time:.4f}s ({seq_time / cf_proc_time:.2f}x faster)")


if __name__ == "__main__":
    main()