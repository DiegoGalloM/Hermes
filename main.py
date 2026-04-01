import sys
sys.stdout.reconfigure(encoding='utf-8')

from fetcher import fetch_all_articles, get_todays_profile
from curator import run_curation
from telegram import send_digest

def notify_error(message):
    """Send an error notification to Telegram."""
    try:
        from telegram import send_message
        send_message(message)
        print(f"⚠️ Error notification sent to Telegram.")
    except Exception as e:
        print(f"❌ Could not send error notification: {e}")

def main():
    print("🚀 Starting Hermes...")

    try:
        profile = get_todays_profile()
    except Exception as e:
        print(f"❌ Failed to load profile: {e}")
        sys.exit(1)

    try:
        articles = fetch_all_articles(profile)
    except Exception as e:
        print(f"❌ Failed to fetch articles: {e}")
        notify_error(f"⚠️ Hermes — fetch failed:\n{e}")
        sys.exit(1)

    if not articles:
        print("❌ No articles fetched. Aborting.")
        notify_error("⚠️ Hermes — no articles fetched today.")
        sys.exit(1)

    try:
        digest = run_curation(articles, profile)
    except RuntimeError as e:
        error_str = str(e)
        print(f"❌ Curation failed: {error_str}")

        if error_str.startswith("BILLING"):
            notify_error("🚨 Hermes — OUT OF CREDITS\nAdd credits at console.anthropic.com")
        elif error_str.startswith("AUTH"):
            notify_error("🚨 Hermes — INVALID API KEY\nCheck your GitHub secrets.")
        elif error_str.startswith("DOWNTIME") or error_str.startswith("CONNECTION"):
            notify_error("⚠️ Hermes — Anthropic is unreachable. Will retry tomorrow.")
        else:
            notify_error(f"⚠️ Hermes — curation error:\n{error_str}")
        sys.exit(1)

    try:
        send_digest(digest)
    except Exception as e:
        print(f"❌ Telegram delivery failed: {e}")
        sys.exit(1)

    print("✅ Hermes finished successfully.")

if __name__ == "__main__":
    main()