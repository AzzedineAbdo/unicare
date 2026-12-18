import httpx

from app.security.jwt_auth import make_token

BASE = "http://127.0.0.1:8000"


def h(sub: str) -> dict:
    return {"Authorization": f"Bearer {make_token(sub)}"}


def show(title: str, r: httpx.Response) -> None:
    print(f"{title}\n  -> HTTP {r.status_code} {r.text[:120]}\n")


with httpx.Client(base_url=BASE) as c:
    r = c.post(
        "/complaints",
        headers=h("stu-1"),
        json={
            "title": "Water leak",
            "description": "Tap broken in hostel B",
            "department": "hostel",
        },
    )
    show("stu-1 creates complaint", r)
    cid = r.json()["complaint_id"]

    show("ATTACK 1 IDOR: stu-2 GET /complaints/{id}",
         c.get(f"/complaints/{cid}", headers=h("stu-2")))
    show("stu-2 lists complaints", c.get("/complaints", headers=h("stu-2")))
    show("ATTACK 2 RBAC: student DELETE",
         c.delete(f"/complaints/{cid}", headers=h("stu-1")))
    show("ATTACK 3 ReBAC: staff-9 PATCH status",
         c.patch(f"/complaints/{cid}/status", headers=h("staff-9"),
                 json={"status": "resolved"}))
    show("ATTACK 4 least privilege: admin GET",
         c.get(f"/complaints/{cid}", headers=h("admin-1")))
    show("CONTROL: stu-1 reads own complaint",
         c.get(f"/complaints/{cid}", headers=h("stu-1")))