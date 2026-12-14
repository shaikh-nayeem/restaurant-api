from fastapi import FastAPI

app = FastAPI(title="Restaurant Ordering API")


@app.get("/health")
def health():
    return {"status": "ok"}
