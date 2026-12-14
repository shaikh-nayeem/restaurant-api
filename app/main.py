from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine

app = FastAPI(title="Restaurant Ordering API")


@app.get("/health")
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        database = "ok"
    except Exception:
        database = "error"
    return {"status": "ok", "database": database}
