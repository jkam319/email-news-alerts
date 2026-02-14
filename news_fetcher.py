import requests
from datetime import datetime, timedelta
from config import NEWS_API_KEY


def fetch_news(search_term, days_back=3):
    """Fetch recent headlines for a broad search term from NewsAPI."""
    from_date = (datetime.utcnow() - timedelta(days=days_back)).strftime("%Y-%m-%d")

    url = "https://newsapi.org/v2/everything"
    params = {
        "q": search_term,
        "from": from_date,
        "sortBy": "publishedAt",
        "language": "en",
        "pageSize": 20,
        "apiKey": NEWS_API_KEY,
    }

    response = requests.get(url, params=params)
    data = response.json()

    if data.get("status") != "ok":
        print(f"  Warning: NewsAPI error for '{search_term}': {data.get('message', 'Unknown error')}")
        return []

    articles = []
    for article in data.get("articles", []):
        articles.append({
            "title": article.get("title", "No title"),
            "source": article.get("source", {}).get("name", "Unknown"),
            "url": article.get("url", ""),
            "published_at": article.get("publishedAt", ""),
        })

    return articles


def fetch_all_news(topics, days_back=3):
    """Fetch news for every topic. Returns a dict keyed by search_term."""
    news_by_topic = {}

    for topic in topics:
        search_term = topic["search_term"]
        print(f"  Fetching news for: {search_term}")
        articles = fetch_news(search_term, days_back=days_back)
        news_by_topic[search_term] = articles
        print(f"    Found {len(articles)} article(s)")

    return news_by_topic
