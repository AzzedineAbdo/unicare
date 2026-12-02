import time

import jwt
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.security import jwt_auth
from app.security.jwt_auth import make_token
from app.services import complaint_service as svc
client = TestClient(app)

BODY = {"title": "Water leak", "description": "Tap broken in hostel B", "department": "hostel"}

# Test-only users, registered in the local Users table
from app.database.dynamo import USERS_TABLE, create_tables, resource, seed_users

create_tables()
seed_users()
resource().Table(USERS_TABLE).put_item(Item={"sub": "x-1", "role": "hacker"})


def h(sub, role=None):
    # role comes from the Users table, not the token
    return {"Authorization": f"Bearer {make_token(sub)}"}


def _bearer(tok):
    return {"Authorization": f"Bearer {tok}"}


def _claims(**over):
    now = int(time.time())
    c = {"sub": "stu-1", "iss": jwt_auth.ISSUER, "aud": jwt_auth.AUDIENCE,
         "iat": now, "exp": now + 900}
    c.update(over)
    return c


@pytest.fixture(autouse=True)
def clean():
    svc.reset()
    yield
    svc.reset()


def make():
    r = client.post("/complaints", headers=h("stu-1"), json=BODY)
    assert r.status_code == 201
    return r.json()["complaint_id"]


# ---------- Authorization (TB2) ----------
def test_owner_can_read():
    cid = make()
    assert client.get(f"/complaints/{cid}", headers=h("stu-1")).status_code == 200


def test_idor_other_student_gets_404():
    cid = make()
    assert client.get(f"/complaints/{cid}", headers=h("stu-2")).status_code == 404


def test_other_student_list_is_empty():
    make()
    r = client.get("/complaints", headers=h("stu-2"))
    assert r.status_code == 200 and r.json() == []


def test_student_cannot_delete():
    cid = make()
    assert client.delete(f"/complaints/{cid}", headers=h("stu-1")).status_code == 403


def test_unassigned_staff_cannot_update_status():
    cid = make()
    r = client.patch(f"/complaints/{cid}/status", headers=h("staff-9"), json={"status": "resolved"})
    assert r.status_code == 404


def test_admin_sees_metadata_only():
    cid = make()
    r = client.get(f"/complaints/{cid}", headers=h("admin-1"))
    assert r.status_code == 200
    assert "title" not in r.json() and "description" not in r.json()


def test_mass_assignment_rejected():
    r = client.post("/complaints", headers=h("stu-1"), json={**BODY, "owner_sub": "x"})
    assert r.status_code == 422


def test_unknown_role_denied():
    r = client.get("/complaints", headers=h("x-1"))
    assert r.status_code == 403


# ---------- Token validation (TB1) ----------
def test_jwt_garbage_token_401():
    assert client.get("/complaints", headers=_bearer("abc.def.ghi")).status_code == 401


def test_jwt_tampered_signature_401():
    t = make_token("stu-1")
    assert client.get("/complaints", headers=_bearer(t[:-2] + "xx")).status_code == 401


def test_jwt_expired_401():
    t = jwt.encode(_claims(exp=int(time.time()) - 10), jwt_auth.SECRET, algorithm="HS256")
    assert client.get("/complaints", headers=_bearer(t)).status_code == 401


def test_jwt_wrong_audience_401():
    t = jwt.encode(_claims(aud="other-api"), jwt_auth.SECRET, algorithm="HS256")
    assert client.get("/complaints", headers=_bearer(t)).status_code == 401


def test_jwt_wrong_key_401():
    t = jwt.encode(_claims(), "attacker-key-attacker-key-attacker-key", algorithm="HS256")
    assert client.get("/complaints", headers=_bearer(t)).status_code == 401


def test_jwt_alg_none_401():
    t = jwt.encode(_claims(), key=None, algorithm="none")
    assert client.get("/complaints", headers=_bearer(t)).status_code == 401


def test_jwt_unknown_user_401():
    assert client.get("/complaints", headers=_bearer(make_token("ghost-1"))).status_code == 401


def test_role_claim_in_token_ignored():
    t = jwt.encode(_claims(role="admin"), jwt_auth.SECRET, algorithm="HS256")
    r = client.get("/complaints", headers=_bearer(t))
    assert r.status_code == 200 and r.json() == []  # still a student

def test_admin_cannot_self_assign():
    cid = make()
    r = client.patch(f"/complaints/{cid}/assign", headers=h("admin-1"),
                     json={"assigned_to": "admin-1"})
    assert r.status_code == 403


def test_admin_can_assign_to_staff():
    cid = make()
    r = client.patch(f"/complaints/{cid}/assign", headers=h("admin-1"),
                     json={"assigned_to": "staff-1"})
    assert r.status_code == 200
