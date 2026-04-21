import requests
import json
import time

url = "http://localhost:8964/v1/chat/completions"
data = {
    "model": "1",
    "messages": [{"role": "user", "content": "hi"}],
    "temperature": 0
}

print(f"Testing {url} with model '1'...")
start = time.time()
try:
    resp = requests.post(url, json=data, timeout=600)
    elapsed = time.time() - start
    print(f"Status: {resp.status_code}")
    print(f"Elapsed: {elapsed:.2f}s")
    print(f"Response: {resp.text}")
except Exception as e:
    print(f"Error: {e}")
