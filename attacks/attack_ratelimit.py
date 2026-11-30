import httpx

from app.security.jwt_auth import make_token

BASE = "http://127.0.0.1:8000"
h = {"Authorization": f"Bearer {make_token('stu-2')}"}

with httpx.Client(base_url=BASE) as c:
    codes = [c.get("/complaints", headers=h).status_code for _ in range(20)]
    print(codes)
    print("ATTACK 13 rate limit: 429 appears after 20 requests ->", 429 in codes)
    print("21st request:", c.get("/complaints", headers=h).status_code)