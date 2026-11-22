from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Complaint:
    complaint_id: str
    title: str
    description: str
    department: str
    owner_sub: str
    status: str = "new"
    assigned_to: str | None = None
    deleted: bool = False
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )