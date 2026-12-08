
import os
import requests

token = os.environ["BOT_TOKEN"]
chat_id = os.environ["CHANNEL_ID"]

url = f"https://botapi.rubika.ir/v3/{token}/sendMessage"

response = requests.post(
    url,
    json={
        "chat_id": chat_id,
        "text": "سلام! ربات خبررسان کانال با موفقیت راه‌اندازی شد."
    },
    timeout=30
)

print("Status:", response.status_code)
print("Result:", response.text)
