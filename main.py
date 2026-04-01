import sys
sys.stdout.reconfigure(encoding='utf-8')

from fetcher import fetch_all_articles, get_todays_profile
from curator import run_curation
from telegram import send_digest

def main():
    print("🚀 Starting Hermes...")
    
    profile = get_todays_profile()
    articles = fetch_all_articles(profile)
    
    if not articles:
        print("❌ No articles fetched. Aborting.")
        sys.exit(1)
    
    digest = run_curation(articles, profile)
    send_digest(digest)
    
    print("✅ Hermes finished successfully.")

if __name__ == "__main__":
    main()