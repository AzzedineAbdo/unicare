from dataclasses import dataclass

from fastapi import Header


@dataclass
class CurrentUser:
    sub: str
    role: str


def get_current_user(
    x_dev_sub: str = Header(...),
    x_dev_role: str = Header(...),
) -> CurrentUser:
    # TEMPORARY, INSECURE: replaced by JWT verification in Phase 5
    return CurrentUser(sub=x_dev_sub, role=x_dev_role)