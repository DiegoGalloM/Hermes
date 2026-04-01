import os
import requests
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_message(text):
    """Send a single message to Telegram."""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True
    }
    response = requests.post(url, json=payload, timeout = 10)
    return response.json()

def format_digest(digest):
    """Format the digest for Telegram's Markdown."""
    header = "📰 *HERMES — DAILY DIGEST*\n\n"
    # Escape any characters Telegram's Markdown doesn't like
    formatted = digest.replace("📌", "📌 *").replace("\n🔗", "*\n🔗")
    return header + formatted

def send_digest(digest):
    """Format and send the digest, splitting if too long."""
    formatted = format_digest(digest)

    # Telegram's max message length is 4096 characters
    if len(formatted) <= 4096:
        result = send_message(formatted)
        if result.get("ok"):
            print("✅ Digest sent to Telegram successfully.")
        else:
            print(f"❌ Telegram error: {result}")
    else:
        # Split by story if message is too long
        stories = formatted.split("\n---\n")
        for i, story in enumerate(stories):
            if story.strip():
                result = send_message(story)
                if not result.get("ok"):
                    print(f"❌ Failed to send story {i+1}: {result}")
        print("✅ Digest sent in multiple messages.")

if __name__ == "__main__":
    from fetcher import fetch_all_articles, load_topics
    from curator import run_curation

    topics = load_topics()
    articles = fetch_all_articles()
    digest = run_curation(articles, topics)
    send_digest(digest)