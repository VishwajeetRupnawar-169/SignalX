import requests
import os
from dotenv import load_dotenv

load_dotenv()
_hf_api_key = os.getenv("HUGGINGFACE_API_KEY", "")

headers = {
    "Authorization": f"Bearer {_hf_api_key}",
    "Content-Type": "application/json"
}
data = {
    "model": "meta-llama/Llama-3.1-8B-Instruct",
    "messages": [{"role": "user", "content": "hi"}],
    "max_tokens": 20
}

urls = [
    "https://router.huggingface.co/hf-inference/v1/chat/completions",
    "https://api-inference.huggingface.co/models/meta-llama/Llama-3.1-8B-Instruct/v1/chat/completions",
]

for u in urls:
    print(f"\nTesting {u}")
    res = requests.post(u, json=data, headers=headers)
    print(res.status_code, res.text)
