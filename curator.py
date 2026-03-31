import os
import json
from anthropic import Anthropic
from dotenv import load_dotenv
import sys
sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

client = Anthropic()

def curate_and_summarize(articles, topics):
    """Send raw articles to Claude and get back a curated digest."""

    # Build a readable list of articles to send to Claude
    articles_text = ""
    for i, article in enumerate(articles):
        articles_text += f"""
[{i+1}] {article['title']}
Source: {article['source']}
Description: {article['description']}
URL: {article['url']}
---"""

    # The prompt that tells Claude exactly what to do
    prompt = f"""You are a personal news curator for a reader with the following interests:
{topics['reader_profile']}

Here are today's raw articles pulled from various sources:

{articles_text}

Your job:
1. Ignore irrelevant articles (sports, celebrity gossip, entertainment, product deals)
2. Select the {topics['final_stories_to_send']} most important and relevant stories
3. For each selected story, write one clear paragraph (3-5 sentences) that explains what happened, why it matters, and what to watch next
4. Keep the tone informative and neutral
5. Always include the source URL at the end of each story

Respond in this exact format for each story:

📌 [STORY TITLE]
[Your paragraph here]
🔗 [URL]

---
"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.content[0].text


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