import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration for the CWS Donor Relationship prototype."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(basedir, "instance", "cws.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # CSRF protection (Flask-WTF)
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = None

    # Follow-up horizon used by dashboard/follow-up views
    UPCOMING_WINDOW_DAYS = 14

    # Placeholders for a future real AI provider integration.
    # See app/services/ai_service.py for how these would be used.
    AI_PROVIDER = os.environ.get("AI_PROVIDER", "rule_based")
    AI_API_KEY = os.environ.get("AI_API_KEY", "")
    AI_MODEL = os.environ.get("AI_MODEL", "claude-sonnet-4-6")
