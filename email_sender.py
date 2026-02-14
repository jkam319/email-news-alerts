import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from config import EMAIL_ADDRESS, EMAIL_PASSWORD, EMAIL_TO, SMTP_SERVER, SMTP_PORT


def build_email_html(news_by_topic):
    """Build a clean, colorful HTML email from the fetched news."""
    today = datetime.now().strftime("%B %d, %Y")

    # Color palette for topic sections
    colors = ["#2563eb", "#dc2626", "#059669", "#7c3aed", "#d97706", "#0891b2"]

    html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; background-color: #f3f4f6; margin: 0; padding: 20px;">
      <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">

        <!-- Header -->
        <div style="background-color: #1e293b; color: #ffffff; padding: 24px; text-align: center;">
          <h1 style="margin: 0; font-size: 22px;">Daily News Alert</h1>
          <p style="margin: 8px 0 0; color: #94a3b8; font-size: 14px;">{today}</p>
        </div>

        <div style="padding: 24px;">
    """

    for i, (topic, articles) in enumerate(news_by_topic.items()):
        color = colors[i % len(colors)]

        html += f"""
          <!-- Topic: {topic} -->
          <div style="margin-bottom: 28px;">
            <h2 style="color: {color}; font-size: 18px; border-bottom: 2px solid {color}; padding-bottom: 6px; margin-bottom: 12px;">
              {topic}
            </h2>
        """

        if not articles:
            html += '<p style="color: #6b7280; font-style: italic;">No recent articles found.</p>'
        else:
            for article in articles:
                pub_time = ""
                if article["published_at"]:
                    try:
                        dt = datetime.fromisoformat(article["published_at"].replace("Z", "+00:00"))
                        pub_time = dt.strftime("%I:%M %p")
                    except ValueError:
                        pub_time = article["published_at"]

                html += f"""
                <div style="margin-bottom: 12px; padding: 10px; background-color: #f9fafb; border-radius: 6px;">
                  <a href="{article['url']}" style="color: #1e293b; text-decoration: none; font-weight: 600; font-size: 14px;">
                    {article['title']}
                  </a>
                  <div style="color: #6b7280; font-size: 12px; margin-top: 4px;">
                    {article['source']} &bull; {pub_time}
                  </div>
                </div>
                """

        html += "</div>"

    html += """
        </div>

        <!-- Footer -->
        <div style="background-color: #f1f5f9; padding: 16px; text-align: center; color: #94a3b8; font-size: 12px;">
          Sent by your Email News Alerts app
        </div>

      </div>
    </body>
    </html>
    """

    return html


def send_email(subject, html_body, recipient=None):
    """Send an HTML email via Gmail SMTP. Uses EMAIL_TO if no recipient given."""
    to_address = recipient or EMAIL_TO

    msg = MIMEMultipart("alternative")
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_address
    msg["Subject"] = subject

    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.sendmail(EMAIL_ADDRESS, to_address, msg.as_string())
