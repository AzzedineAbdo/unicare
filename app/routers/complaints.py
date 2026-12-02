from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies.dev_user import CurrentUser
from app.schemas.complaint import (
    AssignUpdate,
    ComplaintCreate,
    ComplaintMetaOut,
    ComplaintOut,
    StatusUpdate,
)
from app.security.authz import authorize
from app.security.jwt_auth import get_current_user
from app.services import complaint_service as svc

router = APIRouter(prefix="/complaints", tags=["complaints"])


def _load(complaint_id: str):
    c = svc.get(complaint_id)
    if c is None:
        raise HTTPException(status_code=404, detail="Not found")
    return c


@router.post("", response_model=ComplaintOut, status_code=status.HTTP_201_CREATED)
def create_complaint(
    body: ComplaintCreate, user: CurrentUser = Depends(get_current_user)
):
    authorize(user, "create")
    return svc.create(user.sub, body.title, body.description, body.department)


@router.get("")
def list_complaints(user: CurrentUser = Depends(get_current_user)):
    authorize(user, "list")
    items = svc.list_all()
    if user.role == "student":
        return [ComplaintOut.model_validate(c, from_attributes=True)
                for c in items if c.owner_sub == user.sub]
    if user.role == "staff":
        return [ComplaintOut.model_validate(c, from_attributes=True)
                for c in items if c.assigned_to == user.sub]
    if user.role == "admin":
        return [ComplaintMetaOut.model_validate(c, from_attributes=True) for c in items]
    return []


@router.get("/{complaint_id}")
def get_complaint(complaint_id: str, user: CurrentUser = Depends(get_current_user)):
    c = _load(complaint_id)
    if user.role == "admin":
        authorize(user, "read_meta", c)
        return ComplaintMetaOut.model_validate(c, from_attributes=True)
    authorize(user, "read", c)
    return ComplaintOut.model_validate(c, from_attributes=True)


@router.patch("/{complaint_id}/status", response_model=ComplaintOut)
def update_status(
    complaint_id: str,
    body: StatusUpdate,
    user: CurrentUser = Depends(get_current_user),
):
    c = _load(complaint_id)
    authorize(user, "update_status", c)
    return svc.set_status(complaint_id, body.status.value)


@router.patch("/{complaint_id}/assign", response_model=ComplaintMetaOut)
def assign_complaint(
    complaint_id: str,
    body: AssignUpdate,
    user: CurrentUser = Depends(get_current_user),
):
    c = _load(complaint_id)
    authorize(user, "assign", c, target=body.assigned_to)
    return svc.assign(complaint_id, body.assigned_to)


@router.delete("/{complaint_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_complaint(
    complaint_id: str, user: CurrentUser = Depends(get_current_user)
):
    c = _load(complaint_id)
    authorize(user, "delete", c)
    svc.soft_delete(complaint_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)