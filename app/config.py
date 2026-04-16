import os
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()


def get_config() -> dict:
    return {
        "SECRET_KEY": os.getenv(
            "SECRET_KEY", "dev-secret-key-with-at-least-thirty-two-characters"
        ),
        "JWT_SECRET_KEY": os.getenv(
            "JWT_SECRET_KEY", "dev-jwt-secret-key-with-at-least-thirty-two-characters"
        ),
        "SQLALCHEMY_DATABASE_URI": os.getenv("DATABASE_URL", "sqlite:///app.db"),
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "JWT_ACCESS_TOKEN_EXPIRES": timedelta(
            minutes=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES_MINUTES", "60"))
        ),
        "PORT": int(os.getenv("PORT", "5000")),
    }
