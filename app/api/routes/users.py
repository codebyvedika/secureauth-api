import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.crud import audit_log as audit_crud
from app.crud.user import delete_user, get_user_by_id, list_users, update_user
from app.db.session import get_db
from app.models.user import RoleEnum, User
from app.schemas.user import UserOut, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserOut)
def get_my_profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=UserOut)
def update_my_profile(
    user_in: UserUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    update_data = user_in.model_dump(exclude_unset=True, exclude={"is_active"})
    updated = update_user(db, current_user, update_data)

    audit_crud.create_log(
        db,
        action="PROFILE_UPDATED",
        user_id=str(current_user.id),
        detail="User updated their own profile",
        ip_address=request.client.host if request.client else None,
    )
    return updated


@router.get("", response_model=list[UserOut], dependencies=[Depends(require_roles(RoleEnum.ADMIN, RoleEnum.MANAGER))])
def get_all_users(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return list_users(db, skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserOut, dependencies=[Depends(require_roles(RoleEnum.ADMIN, RoleEnum.MANAGER))])
def get_user(user_id: uuid.UUID, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_roles(RoleEnum.ADMIN))])
def remove_user(
    user_id: uuid.UUID,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user.id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot delete your own account")

    delete_user(db, user)

    audit_crud.create_log(
        db,
        action="USER_DELETED",
        user_id=str(current_user.id),
        detail=f"Admin deleted user {user_id}",
        ip_address=request.client.host if request.client else None,
    )
    return None