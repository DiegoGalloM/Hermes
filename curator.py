import os
import json
from anthropic import Anthropic
from dotenv import load_dotenv
import sys
sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

client = Anthropic()

def curate_and_summarize(articles, profile):
    """Send raw articles to Claude and get back a curated digest."""
    import anthropic

    articles_text = ""
    for i, article in enumerate(articles):
        articles_text += f"""
[{i+1}] {article['title']}
Source: {article['source']}
Description: {article['description']}
URL: {article['url']}
---"""

    prompt = f"""You are a personal news curator for a reader with the following interests:
{profile['reader_profile']}

Here are today's raw articles pulled from various sources:

{articles_text}

Your job:
1. Ignore irrelevant articles (sports, celebrity gossip, entertainment, product deals)
2. Select the {profile['final_stories_to_send']} most important and relevant stories
3. For each selected story, write one clear paragraph (3-5 sentences) that explains what happened, why it matters, and what to watch next
4. Keep the tone informative and neutral
5. Always include the source URL at the end of each story

Respond in this exact format for each story:

📌 [STORY TITLE]
[Your paragraph here]
🔗 [URL]

---
"""

    try:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return response.content[0].text

    except anthropic.RateLimitError as e:
        error_msg = str(e).lower()
        if "credit" in error_msg or "billing" in error_msg:
            raise RuntimeError("BILLING: Anthropic credits exhausted. Add credits at console.anthropic.com") from e
        else:
            raise RuntimeError("RATE_LIMIT: Anthropic rate limit hit. Will retry tomorrow automatically.") from e

    except anthropic.APIStatusError as e:
        if e.status_code == 401:
            raise RuntimeError("AUTH: Invalid Anthropic API key. Check your .env and GitHub secrets.") from e
        elif e.status_code in (500, 529):
            raise RuntimeError("DOWNTIME: Anthropic API is down. Will retry tomorrow automatically.") from e
        else:
            raise RuntimeError(f"API_ERROR: Anthropic returned status {e.status_code}: {e.message}") from e

    except anthropic.APIConnectionError as e:
        raise RuntimeError("CONNECTION: Could not reach Anthropic API. Check network connectivity.") from e


def run_curation(articles, topics):
    """Main curation function."""
    print("Sending articles to Claude for curation...")
    digest = curate_and_summarize(articles, topics)
    print("\n--- YOUR DAILY DIGEST ---\n")
    print(digest)
    return digest


if __name__ == "__main__":
    # For testing, import and run the fetcher first
    from fetcher import fetch_all_articles, load_topics

    topics = load_topics()
    articles = fetch_all_articles()
    digest = run_curation(articles, topics)