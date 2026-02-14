from datetime import datetime
from config import TOPICS, NEWS_API_KEY, ANTHROPIC_API_KEY, EMAIL_ADDRESS
from news_fetcher import fetch_all_news
from ai_filter import filter_all_news
from email_sender import build_email_html, send_email


def main():
    print("=" * 50)
    print("  Email News Alerts (AI-Powered)")
    print("=" * 50)

    # Quick config check
    if not NEWS_API_KEY or NEWS_API_KEY == "your_api_key_here":
        print("\nError: Please set your NEWS_API_KEY in the .env file.")
        print("Sign up at https://newsapi.org to get a free key.")
        return

    if not ANTHROPIC_API_KEY or ANTHROPIC_API_KEY == "your_anthropic_api_key_here":
        print("\nError: Please set your ANTHROPIC_API_KEY in the .env file.")
        print("Get one at https://console.anthropic.com")
        return

    if not EMAIL_ADDRESS or EMAIL_ADDRESS == "your_email@outlook.com":
        print("\nError: Please set your EMAIL_ADDRESS in the .env file.")
        return

    # Step 1: Fetch news (broad search)
    print(f"\nStep 1: Fetching news for {len(TOPICS)} topic(s)...\n")
    news_by_topic = fetch_all_news(TOPICS)

    total_fetched = sum(len(a) for a in news_by_topic.values())
    if total_fetched == 0:
        print("\nNo articles found for any topic. Skipping email.")
        return

    # Step 2: AI filtering
    print(f"\nStep 2: AI filtering {total_fetched} article(s)...\n")
    filtered_news = filter_all_news(news_by_topic, TOPICS)

    total_kept = sum(len(a) for a in filtered_news.values())
    if total_kept == 0:
        print("\nAI filtered out all articles — nothing matched. No email sent.")
        return

    print(f"\n  Kept {total_kept} relevant article(s) out of {total_fetched}")

    # Step 3: Build and send email
    print("\nStep 3: Sending email...")
    today = datetime.now().strftime("%B %d, %Y")
    subject = f"Your News Alert — {today}"
    html_body = build_email_html(filtered_news)

    try:
        send_email(subject, html_body)
        print("\nDone! Check your inbox.")
    except Exception as e:
        print(f"\nFailed to send email: {e}")
        print("Check your EMAIL_ADDRESS and EMAIL_PASSWORD in .env.")


if __name__ == "__main__":
    main()
