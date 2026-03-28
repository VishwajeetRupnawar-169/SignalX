import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.environ.get("HUGGINGFACE_API_KEY"),
)

try:
    completion = client.chat.completions.create(
        model=os.environ.get("HF_MODEL", "meta-llama/Llama-3.1-8B-Instruct"),
        messages=[{"role": "user", "content": "Explain relativity in one sentence."}],
        max_tokens=50
    )
    print("SUCCESS: ", completion.choices[0].message.content)
except Exception as e:
    print("ERROR: ", e)
