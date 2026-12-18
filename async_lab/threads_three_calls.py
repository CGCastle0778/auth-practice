import httpx
import time
import threading

def fetch (url):
    httpx.get(url)

t1 = threading.Thread(target=fetch, args=("http://127.0.0.1:5001/nutrition/milk",))
t2 = threading.Thread(target=fetch, args=("http://127.0.0.1:5001/nutrition/butter",))
t3 = threading.Thread(target=fetch, args=("http://127.0.0.1:5001/nutrition/flour",))

start = time.perf_counter()

t1.start()
t2.start()
t3.start()

t1.join()
t2.join()
t3.join()

end = time.perf_counter()
print("Threading three calls total:", end - start)