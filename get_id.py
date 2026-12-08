print("HELLO")
import os
import requests
import json

token = os.environ["BOT_TOKEN"]

url = f"https://botapi.rubika.ir/v3/{token}/getUpdates"

response = requests.post(
    url,
    json={"limit": 10},
    timeout=30
)

print(json.dumps(response.json(), indent=2, ensure_ascii=False))
