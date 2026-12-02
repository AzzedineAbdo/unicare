import logging

from fastapi import HTTPException

from app.dependencies.dev_user import CurrentUser
from app.models.complaint import Complaint
from app.security import alerts

log = logging.getLogger("unicare.authz")

# RBAC: which roles may perform which action
ROLE_ACTIONS = {
    "student": {"create", "list", "read"},
    "staff": {"list", "read", "update_status"},
    "admin": {"list", "read_meta", "assign", "delete"},
}


def _decide(user: CurrentUser, action: str, c: Complaint | None,
            target: str | None = None) -> tuple[bool, str]:
    # 1) Explicit denies first
    if c is not None and c.deleted:
        return False, "deny:deleted"
    if action == "assign" and target == user.sub:
        return False, "deny:self-assign"  # guardrail, applies to admin too
    # 2) RBAC
    if action not in ROLE_ACTIONS.get(user.role, set()):
        return False, "deny:rbac"
    # 3) ReBAC (relationship to the record)
    if c is not None:
        if user.role == "student" and c.owner_sub != user.sub:
            return False, "deny:rebac-owner"
        if user.role == "staff" and c.assigned_to != user.sub:
            return False, "deny:rebac-assignee"
    return True, "allow"


def authorize(user: CurrentUser, action: str, c: Complaint | None = None,
              target: str | None = None) -> None:
    allowed, rule = _decide(user, action, c, target)
    log.warning(
        "authz sub=%s role=%s action=%s complaint=%s decision=%s rule=%s",
        user.sub, user.role, action,
        c.complaint_id if c else "-",
        "ALLOW" if allowed else "DENY", rule,
    )
    if not allowed:
        alerts.record_denial(user.sub, rule)
        # Same response for "not yours" and "not found": no existence leak
        status = 403 if rule in ("deny:rbac", "deny:self-assign") else 404
        raise HTTPException(
            status_code=status,
            detail="Forbidden" if status == 403 else "Not found",
        )