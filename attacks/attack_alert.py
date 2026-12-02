import httpx

from app.security.jwt_auth import make_token

BASE = "http://127.0.0.1:8000"
h1 = {"Authorization": f"Bearer {make_token('stu-1')}"}
h2 = {"Authorization": f"Bearer {make_token('stu-2')}"}

with httpx.Client(base_url=BASE) as c:
    cid = c.post("/complaints", headers=h1,
                 json={"title": "Water leak", "description": "Tap broken in hostel B",
                       "department": "hostel"}).json()["complaint_id"]
    for i in range(5):
        r = c.get(f"/complaints/{cid}", headers=h2)
        print(f"probe {i + 1}: HTTP {r.status_code}")
print("check evidence/L7/alerts.log")