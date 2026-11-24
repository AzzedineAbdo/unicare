from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies.dev_user import CurrentUser, get_current_user
from app.schemas.complaint import (
    AssignUpdate,
    ComplaintCreate,
    ComplaintOut,
    StatusUpdate,
)
from app.services import complaint_service as svc

router = APIRouter(prefix="/complaints", tags=["complaints"])


@router.post("", response_model=ComplaintOut, status_code=status.HTTP_201_CREATED)
def create_complaint(
    body: ComplaintCreate, user: CurrentUser = Depends(get_current_user)
):
    # owner comes from the identity, never from the body
    return svc.create(user.sub, body.title, body.description, body.department)


@router.get("", response_model=list[ComplaintOut])
def list_complaints(user: CurrentUser = Depends(get_current_user)):
    return svc.list_all()


@router.get("/{complaint_id}", response_model=ComplaintOut)
def get_complaint(complaint_id: str, user: CurrentUser = Depends(get_current_user)):
    c = svc.get(complaint_id)
    if c is None:
        raise HTTPException(status_code=404, detail="Not found")
    return c


@router.patch("/{complaint_id}/status", response_model=ComplaintOut)
def update_status(
    complaint_id: str,
    body: StatusUpdate,
    user: CurrentUser = Depends(get_current_user),
):
    c = svc.set_status(complaint_id, body.status.value)
    if c is None:
        raise HTTPException(status_code=404, detail="Not found")
    return c


@router.patch("/{complaint_id}/assign", response_model=ComplaintOut)
def assign_complaint(
    complaint_id: str,
    body: AssignUpdate,
    user: CurrentUser = Depends(get_current_user),
):
    c = svc.assign(complaint_id, body.assigned_to)
    if c is None:
        raise HTTPException(status_code=404, detail="Not found")
    return c


@router.delete("/{complaint_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_complaint(
    complaint_id: str, user: CurrentUser = Depends(get_current_user)
):
    if not svc.soft_delete(complaint_id):
        raise HTTPException(status_code=404, detail="Not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)