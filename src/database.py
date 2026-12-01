"""PostgreSQL connection management."""

from sqlalchemy import create_engine, text

from src.config import get_database_url


# Create the engine without opening a connection immediately.
engine = create_engine(
    get_database_url(),
    pool_pre_ping=True,
)


def test_connection() -> dict:
    """Connect to PostgreSQL and return non-sensitive connection details."""

    query = text(
        """
        SELECT
            current_database(),
            current_user,
            current_schema()
        """
    )

    with engine.connect() as connection:
        result = connection.execute(query).one()

    return {
        "database": result[0],
        "user": result[1],
        "schema": result[2],
    }


if __name__ == "__main__":
    details = test_connection()

    print("PostgreSQL connection successful.")
    print(f"Database: {details['database']}")
    print(f"User: {details['user']}")
    print(f"Schema: {details['schema']}")
