import uuid
from datetime import datetime, timezone

from app.database.dynamo import COMPLAINTS_TABLE, resource
from app.models.complaint import Complaint


def _table():
    return resource().Table(COMPLAINTS_TABLE)


def _to_item(c: Complaint) -> dict:
    return {
        "complaint_id": c.complaint_id,
        "title": c.title,
        "description": c.description,
        "department": c.department,
        "owner_sub": c.owner_sub,
        "status": c.status,
        "assigned_to": c.assigned_to or "",
        "deleted": c.deleted,
        "created_at": c.created_at.isoformat(),
    }


def _from_item(i: dict) -> Complaint:
    return Complaint(
        complaint_id=i["complaint_id"],
        title=i["title"],
        description=i["description"],
        department=i["department"],
        owner_sub=i["owner_sub"],
        status=i["status"],
        assigned_to=i["assigned_to"] or None,
        deleted=bool(i["deleted"]),
        created_at=datetime.fromisoformat(i["created_at"]),
    )


def create(owner_sub: str, title: str, description: str, department: str) -> Complaint:
    c = Complaint(
        complaint_id=str(uuid.uuid4()),
        title=title,
        description=description,
        department=department,
        owner_sub=owner_sub,
        created_at=datetime.now(timezone.utc),
    )
    _table().put_item(Item=_to_item(c))
    return c


def _raw_get(complaint_id: str) -> Complaint | None:
    item = _table().get_item(Key={"complaint_id": complaint_id}).get("Item")
    return _from_item(item) if item else None


def get(complaint_id: str) -> Complaint | None:
    c = _raw_get(complaint_id)
    if c is None or c.deleted:
        return None
    return c


def list_all() -> list[Complaint]:
    items = _table().scan().get("Items", [])
    return [c for c in map(_from_item, items) if not c.deleted]


def set_status(complaint_id: str, status: str) -> Complaint | None:
    c = get(complaint_id)
    if c:
        c.status = status
        _table().put_item(Item=_to_item(c))
    return c


def assign(complaint_id: str, staff_sub: str) -> Complaint | None:
    c = get(complaint_id)
    if c:
        c.assigned_to = staff_sub
        _table().put_item(Item=_to_item(c))
    return c


def soft_delete(complaint_id: str) -> bool:
    c = get(complaint_id)
    if not c:
        return False
    c.deleted = True
    _table().put_item(Item=_to_item(c))
    return True


def reset() -> None:
    t = _table()
    for i in t.scan().get("Items", []):
        t.delete_item(Key={"complaint_id": i["complaint_id"]})