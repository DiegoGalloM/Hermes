# Hermes

A Python pipeline that collects the day's news, asks Claude to pick and summarize the stories that matter, and sends the digest to Telegram.

I built it to stop scrolling through headlines, and to learn how to put an LLM inside a program that runs on its own.

> **Status:** working, but paused. The daily run is currently off.

<p align="center">
  <img src="digest.png" width="380" alt="A Hermes digest in Telegram: a summary of a Curiosity rover story with its source link">
</p>

## How it works

```
topics.json  ->  fetcher.py  ->  curator.py  ->  telegram.py
(reader         (NewsAPI)        (Claude API)    (Telegram bot)
 profiles)
```

1. **Pick a topic.** Three reader profiles take turns, one per day: geopolitics, technology and science, and Colombia and Latin America.
2. **Fetch.** `fetcher.py` queries NewsAPI by category and keyword, and removes repeated articles by URL.
3. **Curate.** `curator.py` sends the articles to Claude, which drops the irrelevant ones and writes a short paragraph for up to 6 stories, each with its source link.
4. **Deliver.** `telegram.py` sends the digest, splitting it by story when it passes Telegram's 4,096-character limit.

GitHub Actions can run it every day at 12:00 UTC, or on demand.

## When something fails

A daily job that fails silently is useless, so Hermes tells apart an invalid API key, a rate limit, no credits left and a service that is down. Fetching and curation errors also send me a Telegram message.

## Run it

You need Python 3.11 and keys for [Anthropic](https://console.anthropic.com), [NewsAPI](https://newsapi.org) and a [Telegram bot](https://core.telegram.org/bots).

```bash
git clone https://github.com/DiegoGalloM/Hermes.git
cd Hermes
pip install -r requirements.txt
```

Create a `.env` file:

```
ANTHROPIC_API_KEY=your_key
NEWSAPI_KEY=your_key
TELEGRAM_BOT_TOKEN=your_token
TELEGRAM_CHAT_ID=your_chat_id
```

Then run:

```bash
python main.py
```

To change the topics, edit `topics.json`. To run it daily, add the same four values as GitHub Actions secrets.

## What I would improve

- Add automated tests, starting with duplicate removal and message splitting.
- Measure summary quality against a set of articles I label by hand.
- Use the preferred sources in `topics.json`, which the code does not read yet.
