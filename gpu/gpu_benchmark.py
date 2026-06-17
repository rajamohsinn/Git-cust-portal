import numpy as np
import time
from numba import njit, cuda

N = 1_000_000
data = np.random.rand(N).astype(np.float32)

# --- CPU version using Numba JIT ---
@njit
def compute_cpu(arr):
    result = np.zeros(len(arr), dtype=np.float32)
    for i in range(len(arr)):
        result[i] = arr[i] ** 2 + arr[i] * 0.5
    return result

# --- GPU version using Numba CUDA ---
@cuda.jit
def compute_gpu(arr, result):
    idx = cuda.grid(1)
    if idx < arr.shape[0]:
        result[idx] = arr[idx] ** 2 + arr[idx] * 0.5

print("=" * 50)
print("CUST Cloud Project — CPU vs GPU Benchmark")
print(f"Dataset size: {N:,} elements")
print("=" * 50)

# Warmup CPU
compute_cpu(np.ones(10, dtype=np.float32))

# CPU benchmark
start = time.time()
cpu_result = compute_cpu(data)
cpu_time = time.time() - start
print(f"\nCPU Time  (Numba JIT): {cpu_time:.4f} seconds")

# GPU benchmark
try:
    d_data = cuda.to_device(data)
    d_result = cuda.device_array(N, dtype=np.float32)
    threads = 256
    blocks = (N + threads - 1) // threads

    # Warmup GPU
    compute_gpu[blocks, threads](d_data, d_result)
    cuda.synchronize()

    start = time.time()
    compute_gpu[blocks, threads](d_data, d_result)
    cuda.synchronize()
    gpu_time = time.time() - start

    print(f"GPU Time  (Numba CUDA): {gpu_time:.4f} seconds")
    print(f"\nSpeedup: {cpu_time/gpu_time:.2f}x faster on GPU")
    print("=" * 50)

except Exception as e:
    print(f"\nGPU not available on this machine: {e}")
    print("\nRunning CPU-only benchmark instead:")
    for size in [100_000, 500_000, 1_000_000]:
        arr = np.random.rand(size).astype(np.float32)
        start = time.time()
        compute_cpu(arr)
        t = time.time() - start
        print(f"  {size:>10,} elements → {t:.4f} seconds")
    print("\nNote: GPU acceleration would significantly reduce these times.")
    print("=" * 50)