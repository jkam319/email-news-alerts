import json
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
from apscheduler.schedulers.background import BackgroundScheduler
from config import NEWS_API_KEY, ANTHROPIC_API_KEY, EMAIL_ADDRESS
from news_fetcher import fetch_all_news
from ai_filter import filter_all_news
from email_sender import build_email_html, send_email

app = Flask(__name__)

TOPICS_FILE = os.path.join(os.path.dirname(__file__), "topics.json")

scheduler = BackgroundScheduler()
scheduler.start()


# --- Data helpers ---

def load_topics():
    if os.path.exists(TOPICS_FILE):
        with open(TOPICS_FILE, "r") as f:
            return json.load(f)
    return []


def save_topics(topics):
    with open(TOPICS_FILE, "w") as f:
        json.dump(topics, f, indent=2)


# --- Scheduled send logic ---

def send_alert_for_topic(topic_index):
    """Background job that sends an alert for a single topic."""
    topics = load_topics()

    if topic_index >= len(topics):
        return

    topic = topics[topic_index]
    days_back = topic.get("days_back", 3)

    print(f"\n[{datetime.now().strftime('%H:%M')}] Scheduled alert for: {topic['search_term']}")

    news_by_topic = fetch_all_news([topic], days_back=days_back)
    total_fetched = sum(len(a) for a in news_by_topic.values())

    if total_fetched == 0:
        print("  No articles found. Skipping email.")
        return

    filtered_news = filter_all_news(news_by_topic, [topic])
    total_kept = sum(len(a) for a in filtered_news.values())

    if total_kept == 0:
        print("  AI filtered out all articles. Skipping email.")
        return

    today = datetime.now().strftime("%B %d, %Y")
    subject = f"News Alert: {topic['search_term']} — {today}"
    html_body = build_email_html(filtered_news)

    recipient = topic.get("email_to") or None

    try:
        send_email(subject, html_body, recipient=recipient)
        print(f"  Email sent to {recipient or 'default'}! ({total_kept} articles)")
    except Exception as e:
        print(f"  Email failed: {e}")


def update_all_schedules():
    """Remove all jobs and reschedule based on current topics."""
    # Remove all existing alert jobs
    for job in scheduler.get_jobs():
        if job.id.startswith("topic_"):
            scheduler.remove_job(job.id)

    topics = load_topics()

    for i, topic in enumerate(topics):
        freq = topic.get("frequency", "daily")
        time_str = topic.get("time", "08:00")
        hour, minute = map(int, time_str.split(":"))
        job_id = f"topic_{i}"

        if freq == "daily":
            scheduler.add_job(send_alert_for_topic, "cron", args=[i], hour=hour, minute=minute, id=job_id)
        elif freq == "twice_daily":
            second_hour = (hour + 12) % 24
            scheduler.add_job(send_alert_for_topic, "cron", args=[i], hour=f"{hour},{second_hour}", minute=minute, id=job_id)
        elif freq == "weekly":
            scheduler.add_job(send_alert_for_topic, "cron", args=[i], day_of_week="mon", hour=hour, minute=minute, id=job_id)

        print(f"  Scheduled '{topic['search_term']}': {freq} at {time_str}")


# --- Routes ---

@app.route("/")
def index():
    topics = load_topics()

    # Get next run time for each topic
    for i, topic in enumerate(topics):
        job = scheduler.get_job(f"topic_{i}")
        topic["next_run"] = job.next_run_time.strftime("%b %d at %I:%M %p") if job else None

    return render_template("index.html", topics=topics, status=request.args.get("status"))


@app.route("/add", methods=["POST"])
def add_topic():
    search_term = request.form.get("search_term", "").strip()
    description = request.form.get("description", "").strip()
    frequency = request.form.get("frequency", "daily")
    time = request.form.get("time", "08:00")
    days_back = int(request.form.get("days_back", 3))

    email_to = request.form.get("email_to", "").strip()

    if search_term and description:
        topics = load_topics()
        topics.append({
            "search_term": search_term,
            "description": description,
            "frequency": frequency,
            "time": time,
            "days_back": days_back,
            "email_to": email_to,
        })
        save_topics(topics)
        update_all_schedules()

    return redirect(url_for("index"))


@app.route("/edit/<int:index>", methods=["POST"])
def edit_topic(index):
    topics = load_topics()
    if 0 <= index < len(topics):
        topics[index]["frequency"] = request.form.get("frequency", "daily")
        topics[index]["time"] = request.form.get("time", "08:00")
        topics[index]["days_back"] = int(request.form.get("days_back", 3))
        topics[index]["email_to"] = request.form.get("email_to", "").strip()
        save_topics(topics)
        update_all_schedules()
    return redirect(url_for("index", status="settings_saved"))


@app.route("/delete/<int:index>")
def delete_topic(index):
    topics = load_topics()
    if 0 <= index < len(topics):
        topics.pop(index)
        save_topics(topics)
        update_all_schedules()
    return redirect(url_for("index"))


@app.route("/send", methods=["POST"])
def send_alert():
    topics = load_topics()

    if not topics:
        return redirect(url_for("index", status="no_topics"))

    if not NEWS_API_KEY or NEWS_API_KEY == "your_api_key_here":
        return redirect(url_for("index", status="no_newsapi_key"))

    if not ANTHROPIC_API_KEY or ANTHROPIC_API_KEY == "your_anthropic_api_key_here":
        return redirect(url_for("index", status="no_anthropic_key"))

    # Group topics by recipient email
    from collections import defaultdict
    topics_by_email = defaultdict(list)
    for t in topics:
        recipient = t.get("email_to") or "default"
        topics_by_email[recipient].append(t)

    any_sent = False
    today = datetime.now().strftime("%B %d, %Y")

    for recipient, recipient_topics in topics_by_email.items():
        max_days = max(t.get("days_back", 3) for t in recipient_topics)

        news_by_topic = fetch_all_news(recipient_topics, days_back=max_days)
        total_fetched = sum(len(a) for a in news_by_topic.values())

        if total_fetched == 0:
            continue

        filtered_news = filter_all_news(news_by_topic, recipient_topics)
        total_kept = sum(len(a) for a in filtered_news.values())

        if total_kept == 0:
            continue

        subject = f"Your News Alert — {today}"
        html_body = build_email_html(filtered_news)
        email_to = None if recipient == "default" else recipient

        try:
            send_email(subject, html_body, recipient=email_to)
            any_sent = True
        except Exception as e:
            print(f"Email error for {recipient}: {e}")

    if any_sent:
        return redirect(url_for("index", status="sent"))
    else:
        return redirect(url_for("index", status="no_matches"))


update_all_schedules()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"\n  Open your browser to: http://localhost:{port}\n")
    app.run(host="0.0.0.0", port=port, use_reloader=False)
