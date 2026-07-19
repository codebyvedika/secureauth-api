import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.crud import audit_log as audit_crud
from app.crud.user import get_user_by_id, update_role
from app.db.session import get_db
from app.models.user import RoleEnum, User
from app.schemas.audit_log import AuditLogOut
from app.schemas.user import RoleUpdate, UserOut

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(require_roles(RoleEnum.ADMIN))],
)


@router.patch("/users/{user_id}/role", response_model=UserOut)
def change_user_role(
    user_id: uuid.UUID,
    role_in: RoleUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    old_role = user.role.value
    updated_user = update_role(db, user, role_in.role)

    audit_crud.create_log(
        db,
        action="ROLE_CHANGED",
        user_id=str(current_user.id),
        detail=f"Changed role of {user.email} from {old_role} to {role_in.role.value}",
        ip_address=request.client.host if request.client else None,
    )
    return updated_user


@router.get("/audit-logs", response_model=list[AuditLogOut])
def get_audit_logs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return audit_crud.list_logs(db, skip=skip, limit=limit)