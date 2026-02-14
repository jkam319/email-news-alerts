import anthropic
from config import ANTHROPIC_API_KEY


client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def filter_articles(articles, description):
    """Use Claude to decide which articles match the user's description."""
    if not articles:
        return []

    # Build a numbered list of article titles for Claude to evaluate
    article_list = ""
    for i, article in enumerate(articles):
        article_list += f"{i+1}. {article['title']} (Source: {article['source']})\n"

    prompt = f"""You are a news filtering assistant. The user wants to receive articles that match this description:

"{description}"

Here are the articles to evaluate:

{article_list}

For each article, decide if it is relevant to the user's description.
Reply with ONLY the numbers of the relevant articles, separated by commas.
If none are relevant, reply with "NONE".
Example response: 1, 3, 5"""

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}],
    )

    reply = response.content[0].text.strip()

    if reply == "NONE":
        return []

    # Parse the numbers from Claude's response
    matching = []
    for part in reply.split(","):
        part = part.strip()
        if part.isdigit():
            idx = int(part) - 1
            if 0 <= idx < len(articles):
                matching.append(articles[idx])

    return matching


def filter_all_news(news_by_topic, topics):
    """Filter articles for each topic using AI."""
    filtered = {}

    for topic in topics:
        description = topic["description"]
        search_term = topic["search_term"]
        articles = news_by_topic.get(search_term, [])

        print(f"  AI filtering for: {description}")
        matched = filter_articles(articles, description)
        print(f"    Kept {len(matched)} of {len(articles)} article(s)")

        filtered[description] = matched

    return filtered
