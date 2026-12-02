import httpx

from app.security.jwt_auth import make_token

BASE = "http://127.0.0.1:8000"
h1 = {"Authorization": f"Bearer {make_token('stu-1')}"}
ha = {"Authorization": f"Bearer {make_token('admin-1')}"}

with httpx.Client(base_url=BASE) as c:
    cid = c.post("/complaints", headers=h1,
                 json={"title": "Water leak", "description": "Tap broken in hostel B",
                       "department": "hostel"}).json()["complaint_id"]
    r = c.patch(f"/complaints/{cid}/assign", headers=ha, json={"assigned_to": "admin-1"})
    print("ATTACK 16 admin self-assign ->", r.status_code, r.text)