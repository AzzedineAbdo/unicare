import httpx

BASE = "http://127.0.0.1:8000"


def h(sub: str, role: str) -> dict:
    return {"X-Dev-Sub": sub, "X-Dev-Role": role}


def show(title: str, r: httpx.Response) -> None:
    print(f"{title}\n  -> HTTP {r.status_code} {r.text[:120]}\n")


with httpx.Client(base_url=BASE) as c:
    # Setup: stu-1 creates a complaint
    r = c.post(
        "/complaints",
        headers=h("stu-1", "student"),
        json={
            "title": "Water leak",
            "description": "Tap broken in hostel B",
            "department": "hostel",
        },
    )
    show("stu-1 creates complaint", r)
    cid = r.json()["complaint_id"]

    # Attack 1: IDOR - stu-2 reads stu-1's complaint by ID
    show("ATTACK 1 IDOR: stu-2 GET /complaints/{id}",
         c.get(f"/complaints/{cid}", headers=h("stu-2", "student")))

    # stu-2 lists complaints (must be empty)
    show("stu-2 lists complaints",
         c.get("/complaints", headers=h("stu-2", "student")))

    # Attack 2: student tries admin operation (delete)
    show("ATTACK 2 RBAC: student DELETE",
         c.delete(f"/complaints/{cid}", headers=h("stu-1", "student")))

    # Attack 3: unassigned staff tries to change status
    show("ATTACK 3 ReBAC: staff-9 PATCH status",
         c.patch(f"/complaints/{cid}/status",
                 headers=h("staff-9", "staff"),
                 json={"status": "resolved"}))

    # Attack 4: admin tries to read full content (must be metadata only)
    show("ATTACK 4 least privilege: admin GET",
         c.get(f"/complaints/{cid}", headers=h("admin-1", "admin")))

    # Legit: owner still reads own complaint
    show("CONTROL: stu-1 reads own complaint",
         c.get(f"/complaints/{cid}", headers=h("stu-1", "student")))