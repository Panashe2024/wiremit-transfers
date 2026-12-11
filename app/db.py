
"""Database connection. All settings come from environment variables."""

import os

import psycopg
from psycopg.rows import dict_row


def get_connection() -> psycopg.Connection:
    """Open a PostgreSQL connection. Rows are returned as dictionaries."""
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "wiremit"),
        user=os.getenv("DB_USER", "wiremit"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=3,
        row_factory=dict_row,
    )


def get_db():
    """Provide one database connection for each API request."""
    with get_connection() as conn:
        yield conn
