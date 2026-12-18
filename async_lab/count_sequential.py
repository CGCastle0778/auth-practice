import time

start = time.perf_counter()

total = 0
for i in range(50_000_000):
    total += i

end = time.perf_counter()
print("Sequential count total:", end - start)
print("Final total:", total)    