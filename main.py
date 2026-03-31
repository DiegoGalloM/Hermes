import sys
sys.stdout.reconfigure(encoding='utf-8')

from fetcher import fetch_all_articles, load_topics
from curator import run_curation
from telegram import send_digest

def main():
    print("🚀 Starting Hermes...")
    
    topics = load_topics()
    articles = fetch_all_articles()
    
    if not articles:
        print("❌ No articles fetched. Aborting.")
        sys.exit(1)
    
    digest = run_curation(articles, topics)
    send_digest(digest)
    
    print("✅ Hermes finished successfully.")

if __name__ == "__main__":
    main()