from fastapi import FastAPI

from app.db import get_conn
from app.routers import products, users

app = FastAPI(title="Mini Marketplace")
app.include_router(users.router)
app.include_router(products.router)


@app.get("/health")
def health():
    with get_conn() as conn:
        conn.execute("SELECT 1")
    return {"status": "ok"}