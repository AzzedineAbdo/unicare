import logging

from fastapi import FastAPI

from app.routers import complaints

# Make our authorization decision logs visible on the console
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

app = FastAPI(title="UniCare", version="0.1.0")
app.include_router(complaints.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}