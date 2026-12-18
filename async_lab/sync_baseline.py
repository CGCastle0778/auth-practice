import httpx
import time

start = time.perf_counter()
response = httpx.get("http://127.0.0.1:5001/nutrition/eggs")
end = time.perf_counter()
print("One call total:", end - start)

start = time.perf_counter()
response = httpx.get("http://127.0.0.1:5001/nutrition/milk")
response = httpx.get("http://127.0.0.1:5001/nutrition/butter")
response = httpx.get("http://127.0.0.1:5001/nutrition/flour")
end = time.perf_counter()
print("Three calls total:", end - start)

start = time.perf_counter()
response = httpx.get("http://127.0.0.1:5001/nutrition/bacon")
response = httpx.get("http://127.0.0.1:5001/nutrition/sausage")
response = httpx.get("http://127.0.0.1:5001/nutrition/ham")
response = httpx.get("http://127.0.0.1:5001/nutrition/steak")
response = httpx.get("http://127.0.0.1:5001/nutrition/potato")
end = time.perf_counter()
print("Five calls total:", end - start)