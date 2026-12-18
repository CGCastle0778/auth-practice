import time
import threading

N = 50_000_000
mid = N // 2
results = [0, 0]

def sum_range(start, end, index):
    total = 0
    for i in range(start, end):
        total += i
    results[index] = total

t1 = threading.Thread(target=sum_range, args=(0, mid, 0))
t2 = threading.Thread(target=sum_range, args=(mid, N, 1))

start_time = time.perf_counter()

t1.start()
t2.start()

t1.join()
t2.join()

end_time = time.perf_counter()

print("Threaded count total:", end_time - start_time)
print("Combined total:", results[0] + results[1])