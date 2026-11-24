from fastapi import FastAPI

from app.routers import complaints

app = FastAPI(title="UniCare", version="0.1.0")
app.include_router(complaints.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}