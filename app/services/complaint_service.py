import uuid

from app.models.complaint import Complaint

# In-memory store for Phase 3 only. Replaced by DynamoDB in Phase 4.
_DB: dict[str, Complaint] = {}


def create(owner_sub: str, title: str, description: str, department: str) -> Complaint:
    complaint = Complaint(
        complaint_id=str(uuid.uuid4()),
        title=title,
        description=description,
        department=department,
        owner_sub=owner_sub,
    )
    _DB[complaint.complaint_id] = complaint
    return complaint


def get(complaint_id: str) -> Complaint | None:
    c = _DB.get(complaint_id)
    if c is None or c.deleted:
        return None
    return c


def list_all() -> list[Complaint]:
    return [c for c in _DB.values() if not c.deleted]


def set_status(complaint_id: str, status: str) -> Complaint | None:
    c = get(complaint_id)
    if c:
        c.status = status
    return c


def assign(complaint_id: str, staff_sub: str) -> Complaint | None:
    c = get(complaint_id)
    if c:
        c.assigned_to = staff_sub
    return c


def soft_delete(complaint_id: str) -> bool:
    c = get(complaint_id)
    if not c:
        return False
    c.deleted = True
    return True


def reset() -> None:
    _DB.clear()