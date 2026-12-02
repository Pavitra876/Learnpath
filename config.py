import os

BASE = os.path.abspath(os.path.dirname(__file__))


def _db_url():
    url = os.environ.get("DATABASE_URL")
    if not url:
        return "sqlite:///" + os.path.join(BASE, "instance", "learnpath.db")
    return url.replace("postgres://", "postgresql://", 1)  # SQLAlchemy needs 'postgresql://'


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = _db_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    MODEL_DIR = os.path.join(BASE, "ml", "artifacts")

    # --- recommendation engine ---
    SEQ_LEN = 6            # LSTM input window (last N completed materials)
    TOP_K = 5              # recommendations shown to a student
    RANK_WEIGHTS = {"model": 0.35, "weakness": 0.20, "relevance": 0.20, "difficulty": 0.15, "style": 0.10}

    # --- student profile / roadmap thresholds (percent) ---
    EWMA_ALPHA = 0.6       # weight of the newest quiz in the mastery estimate
    WEAK_BELOW = 60
    STRONG_ABOVE = 80
    COMPLETE_AT = 70       # quiz score that completes a topic
    REVISE_BELOW = 50      # quiz score that sends a topic back to "needs revision"
    DIAG_KNOWN = 75        # diagnostic score at/above which a topic is skipped
    DIAG_PARTIAL = 40      # between PARTIAL and KNOWN -> revision topic
