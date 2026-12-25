import os

import psycopg

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://marketplace:marketplace@localhost:5432/marketplace",
)


def get_conn():
    return psycopg.connect(DATABASE_URL)