from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class Status(str, Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"


class StrictModel(BaseModel):
    # Reject any field not declared here (blocks mass assignment)
    model_config = ConfigDict(extra="forbid")


class ComplaintCreate(StrictModel):
    # The ONLY fields a student may send. Owner comes from the token, never the body.
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=10, max_length=2000)
    department: str = Field(min_length=2, max_length=50)


class StatusUpdate(StrictModel):
    status: Status


class AssignUpdate(StrictModel):
    assigned_to: str = Field(min_length=1, max_length=64)


class ComplaintOut(BaseModel):
    # Full view: student (owner) and assigned staff
    complaint_id: str
    title: str
    description: str
    department: str
    status: Status
    owner_sub: str
    assigned_to: str | None = None
    created_at: datetime


class ComplaintMetaOut(BaseModel):
    # Admin view: metadata only, NO title/description text
    complaint_id: str
    department: str
    status: Status
    assigned_to: str | None = None
    created_at: datetime