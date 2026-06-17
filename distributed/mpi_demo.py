from mpi4py import MPI
import time

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

students = list(range(1, 101))

if rank == 0:
    chunk_size = len(students) // size
    chunks = [students[i*chunk_size:(i+1)*chunk_size] for i in range(size)]
    print(f"[Master Process] Distributing {len(students)} students across {size} processes")
else:
    chunks = None

local_chunk = comm.scatter(chunks, root=0)

time.sleep(0.1)
local_result = sum(local_chunk)

print(f"[Process {rank}] Handled students {local_chunk[0]} to {local_chunk[-1]}, sum = {local_result}")

all_results = comm.gather(local_result, root=0)

if rank == 0:
    total = sum(all_results)
    print(f"[Master Process] All done. Total sum = {total}")
    print(f"[Master Process] Each process handled {chunk_size} students")