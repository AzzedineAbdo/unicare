import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import complaint_service as svc

client = TestClient(app)

BODY = {"title": "Water leak", "description": "Tap broken in hostel B", "department": "hostel"}


def h(sub, role):
    return {"X-Dev-Sub": sub, "X-Dev-Role": role}


@pytest.fixture(autouse=True)
def clean():
    svc.reset()
    yield
    svc.reset()


def make():
    r = client.post("/complaints", headers=h("stu-1", "student"), json=BODY)
    assert r.status_code == 201
    return r.json()["complaint_id"]


def test_owner_can_read():
    cid = make()
    assert client.get(f"/complaints/{cid}", headers=h("stu-1", "student")).status_code == 200


def test_idor_other_student_gets_404():
    cid = make()
    assert client.get(f"/complaints/{cid}", headers=h("stu-2", "student")).status_code == 404


def test_other_student_list_is_empty():
    make()
    r = client.get("/complaints", headers=h("stu-2", "student"))
    assert r.status_code == 200 and r.json() == []


def test_student_cannot_delete():
    cid = make()
    assert client.delete(f"/complaints/{cid}", headers=h("stu-1", "student")).status_code == 403


def test_unassigned_staff_cannot_update_status():
    cid = make()
    r = client.patch(f"/complaints/{cid}/status", headers=h("staff-9", "staff"), json={"status": "resolved"})
    assert r.status_code == 404


def test_admin_sees_metadata_only():
    cid = make()
    r = client.get(f"/complaints/{cid}", headers=h("admin-1", "admin"))
    assert r.status_code == 200
    assert "title" not in r.json() and "description" not in r.json()


def test_mass_assignment_rejected():
    r = client.post("/complaints", headers=h("stu-1", "student"), json={**BODY, "owner_sub": "x"})
    assert r.status_code == 422


def test_unknown_role_denied():
    r = client.get("/complaints", headers=h("x-1", "hacker"))
    assert r.status_code == 403