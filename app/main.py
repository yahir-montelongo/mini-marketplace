import psycopg
from fastapi import FastAPI

DATABASE_URL = "postgresql://marketplace:marketplace@localhost:5432/marketplace"

app = FastAPI(title="Mini Marketplace")


@app.get("/health")
def health():
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("SELECT 1")
    return {"status": "ok"}