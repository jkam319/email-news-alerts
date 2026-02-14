import os
from dotenv import load_dotenv

# Load secrets from .env file
load_dotenv()

# --- Your Topics ---
# Write what you want to hear about in plain English!
# "search_term" is the broad keyword to find articles.
# "description" tells the AI exactly what you're looking for.
TOPICS = [
    {
        "search_term": "Bombardier",
        "description": "News about corporate developments at Bombardier, such as mergers, acquisitions, partnerships, restructuring, or strategic business moves",
    },
]

# --- API Keys ---
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# --- Email Settings ---
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_TO = os.getenv("EMAIL_TO")

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
