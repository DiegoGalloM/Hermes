import requests
import json
import os
from dotenv import load_dotenv
from datetime import date

# Load your API keys from .env
load_dotenv()
NEWS_API_KEY = os.getenv("NEWSAPI_KEY")



def get_todays_profile():
    """Calculate which profile to use based on days since start date."""
    topics = load_topics()
    start = date.fromisoformat(topics["start_date"])
    days_elapsed = (date.today() - start).days
    profile_index = days_elapsed % len(topics["profiles"])
    profile = topics["profiles"][profile_index]
    print(f"📋 Today's profile: {profile['name']} (Profile {profile_index + 1})")
    return profile

def load_topics():
    """Read the topics configuration file."""
    with open("topics.json", "r") as f:
        return json.load(f)

def fetch_by_category(category, max_articles):
    """Fetch top headlines for a given category."""
    try:
        url = "https://newsapi.org/v2/top-headlines"
        params = {
            "category": category,
            "language": "en",
            "pageSize": max_articles,
            "apiKey": NEWS_API_KEY
        }
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        if data.get("status") == "error":
            code = data.get("code", "unknown")
            if code == "apiKeyInvalid":
                raise RuntimeError("AUTH: NewsAPI key is invalid. Check your .env and GitHub secrets.")
            elif code == "rateLimited":
                raise RuntimeError("RATE_LIMIT: NewsAPI rate limit hit. Will retry tomorrow automatically.")
            else:
                raise RuntimeError(f"NEWSAPI_ERROR: {data.get('message', 'Unknown error')}")

        return data.get("articles", [])

    except requests.exceptions.ConnectionError:
        raise RuntimeError("CONNECTION: Could not reach NewsAPI. Check network connectivity.")
    except requests.exceptions.Timeout:
        raise RuntimeError("TIMEOUT: NewsAPI did not respond in time. Will retry tomorrow.")

def fetch_by_keyword(keyword, max_articles):
    """Fetch articles matching a specific keyword."""
    try:
        url = "https://newsapi.org/v2/everything"
        params = {
            "q": keyword,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": max_articles,
            "apiKey": NEWS_API_KEY
        }
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        if data.get("status") == "error":
            code = data.get("code", "unknown")
            if code == "apiKeyInvalid":
                raise RuntimeError("AUTH: NewsAPI key is invalid. Check your .env and GitHub secrets.")
            elif code == "rateLimited":
                raise RuntimeError("RATE_LIMIT: NewsAPI rate limit hit. Will retry tomorrow automatically.")
            else:
                raise RuntimeError(f"NEWSAPI_ERROR: {data.get('message', 'Unknown error')}")

        return data.get("articles", [])

    except requests.exceptions.ConnectionError:
        raise RuntimeError("CONNECTION: Could not reach NewsAPI. Check network connectivity.")
    except requests.exceptions.Timeout:
        raise RuntimeError("TIMEOUT: NewsAPI did not respond in time. Will retry tomorrow.")

def clean_article(article):
    """Extract only the fields we care about from each article."""
    return {
        "title": article.get("title", "No title"),
        "description": article.get("description", "No description"),
        "url": article.get("url", ""),
        "source": article.get("source", {}).get("name", "Unknown"),
        "publishedAt": article.get("publishedAt", "")
    }

def fetch_all_articles(profile):
    """Main function — fetch articles from selected profile."""
    all_articles = []
    seen_urls = set()  # Avoid duplicates

    # Fetch by category
    for category in profile["categories"]:
        print(f"Fetching category: {category}")
        articles = fetch_by_category(category, profile["max_articles_per_topic"])
        for article in articles:
            url = article.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_articles.append(clean_article(article))

    # Fetch by keyword
    for keyword in profile["keywords"]:
        print(f"Fetching keyword: {keyword}")
        articles = fetch_by_keyword(keyword, profile["max_articles_per_topic"])
        for article in articles:
            url = article.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_articles.append(clean_article(article))

    print(f"\nTotal articles fetched: {len(all_articles)}")
    return all_articles

# This block runs only when you execute this file directly
if __name__ == "__main__":
    articles = fetch_all_articles()
    print("\n--- SAMPLE ARTICLES ---")
    for i, article in enumerate(articles[:5]):
        print(f"\n[{i+1}] {article['title']}")
        print(f"    Source: {article['source']}")
        print(f"    URL: {article['url']}")