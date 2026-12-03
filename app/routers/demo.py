from fastapi import APIRouter
from fastapi.responses import FileResponse

from app.security.jwt_auth import make_token

router = APIRouter()


@router.post("/dev/token/{sub}")
def dev_token(sub: str):
    # LOCAL DEMO ONLY. Never deploy this endpoint.
    return {"token": make_token(sub)}


@router.get("/", include_in_schema=False)
def page():
    return FileResponse("app/static/index.html")