import requests
import json
import time

url = "http://localhost:8964/v1/chat/completions"

with open("large_prompt.json", "r") as f:
    task_json = f.read()

prompt = f"""You are an expert abstract grid reasoning solver. 
You will be provided with a few training input/output grid pairs, where the numbers 0-9 represent colors.
Find the underlying transformation rule and apply it to the final TEST INPUT grid.

Return your thoughts inside a <rule>...</rule> block. Describe the transformation rule precisely.
Then, return the TEST OUTPUT grid as a JSON 2D list of integers inside a <grid>...</grid> block.

TASK DATA:
{task_json}
"""

data = {
    "model": "1",
    "messages": [{"role": "user", "content": prompt}],
    "temperature": 0
}

print(f"Testing {url} with large prompt (task_id: {json.loads(task_json)['task_id']})...")
start = time.time()
try:
    resp = requests.post(url, json=data, timeout=600, stream=True)
    print(f"Status Code: {resp.status_code}")
    
    # Try reading the response iteratively if it's large
    content = ""
    for chunk in resp.iter_content(chunk_size=1024):
        if chunk:
            print(".", end="", flush=True)
            content += chunk.decode('utf-8', errors='ignore')
            
    elapsed = time.time() - start
    print(f"\nElapsed: {elapsed:.2f}s")
    if resp.status_code != 200:
        print(f"Error Body: {content}")
    else:
        print(f"Success! Content length: {len(content)}")
except Exception as e:
    print(f"\nError: {e}")
