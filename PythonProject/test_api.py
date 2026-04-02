import requests
import json

url = "http://localhost:8000/chat"
data = {
    "messages": [
        {"role": "user", "content": "请用一句话介绍自己"}
    ]
}

response = requests.post(url, json=data)
print(f"状态码: {response.status_code}")
result = response.json()
print(f"模型: {result.get('provider')} / {result.get('model')}")
print(f"回答: {result.get('response')}")