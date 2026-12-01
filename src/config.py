"""Load and validate application configuration."""

import os

from dotenv import load_dotenv
from sqlalchemy import URL

# Load environment variables from the project's .env file.
load_dotenv()


def get_database_url() -> URL:
    """Build a validated SQLAlchemy PostgreSQL connection URL."""

    required_settings = {
        "DB_HOST": os.getenv("DB_HOST"),
        "DB_NAME": os.getenv("DB_NAME"),
        "DB_USER": os.getenv("DB_USER"),
        "DB_PASSWORD": os.getenv("DB_PASSWORD"),
    }

    missing_settings = [
        name
        for name, value in required_settings.items()
        if not value
    ]

    if missing_settings:
        raise ValueError(
            "Missing required database settings: "
            + ", ".join(missing_settings)
        )

    try:
        port = int(os.getenv("DB_PORT", "5432"))
    except ValueError as exc:
        raise ValueError("DB_PORT must be a valid integer.") from exc

    if not 1 <= port <= 65535:
        raise ValueError("DB_PORT must be between 1 and 65535.")

    return URL.create(
        drivername="postgresql+psycopg",
        username=required_settings["DB_USER"],
        password=required_settings["DB_PASSWORD"],
        host=required_settings["DB_HOST"],
        port=port,
        database=required_settings["DB_NAME"],
    )
