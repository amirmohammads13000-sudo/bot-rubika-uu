
import os
import re
import json
import html
import requests
import feedparser

TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]

FEEDS = {
    "BBC فارسی": "https://feeds.bbci.co.uk/persian/rss.xml",
    "تسنیم": "https://www.tasnimnews.ir/fa/rss/feed/0/0/8/1/TopStories",
    "ایسنا": "https://www.isna.ir/rss",
    "خبرآنلاین": "https://www.khabaronline.ir/rss",
    "صداوسیما": "https://www.irib-news.ir/fa/rss/allnews?",
}

STATE_FILE = "sent_news.json"

def load_sent():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_sent(sent):
    with open(STATE_FILE, "w", encoding="utf-8") as file:
        json.dump(sent, file, ensure_ascii=False, indent=2)

def clean_text(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = html.unescape(text)
    return " ".join(text.split())

def is_urgent(title):
    urgent_words = [
        "فوری",
        "خبر فوری",
        "لحظه‌ای",
        "لحظه ای",
    ]
    normalized = title.replace("\u200c", " ")
    return any(word in normalized for word in urgent_words)

def send_message(text, link=None):
    url = f"https://botapi.rubika.ir/v3/{TOKEN}/sendMessage"

    payload = {
        "chat_id": CHANNEL_ID,
        "text": text
    }

    if link and link.startswith(("https://", "http://")):
        payload["inline_keypad"] = {
            "rows": [
                {
                    "buttons": [
                        {
                            "id": "news_link",
                            "type": "Link",
                            "button_text": "🔗 مشاهده خبر",
                            "button_link": {
                                "type": "url",
                                "link_url": link
                            }
                        }
                    ]
                }
            ]
        }

    response = requests.post(
        url,
        json=payload,
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    if result.get("status") != "OK":
        raise RuntimeError(f"Rubika API error: {result}")

sent = load_sent()
first_run = not sent

for source, feed_url in FEEDS.items():
    try:
        feed = feedparser.parse(feed_url)

        if not feed.entries:
            print(f"No news found: {source}")
            continue

        new_entries = []

        for entry in feed.entries:
            news_id = (
                entry.get("id")
                or entry.get("link")
                or entry.get("title")
            )

            if news_id and news_id not in sent:
                new_entries.append((news_id, entry))

        if first_run:
            new_entries = new_entries[:1]
        else:
            new_entries = new_entries[:5]

        for news_id, entry in reversed(new_entries):
            title = clean_text(entry.get("title", "خبر جدید"))
            summary = clean_text(entry.get("summary", ""))
            link = entry.get("link", "")

            emoji = "🚨" if is_urgent(title) else "🔴"

            message = f"{emoji} {title}\n\n"

            if summary:
                message += summary[:700] + "\n\n"

            message += f"🌐 منبع: {source}\n\n"
            message += "📰🔴 @SALIBNEWS"

            send_message(message, link)

            sent[news_id] = True
            save_sent(sent)

            print(f"Sent: {title}")

    except Exception as error:
        print(f"Error in {source}: {error}")

save_sent(sent)
