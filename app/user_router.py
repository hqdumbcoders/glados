from fastapi import APIRouter, Depends, status, HTTPException, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import UserCreate, UserResponse, UserUpdate, UserStatusUpdate
from app.user_service import UserService
from app.exceptions import UserAlreadyExistsError, UserNotFoundError, PermissionDeniedError, UserDeletedError

router = APIRouter()

@router.post("/api/v1/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    service = UserService(db)
    try:
        return service.create_user(
            username=user.username, 
            password=user.password,
            telegram_id=user.telegram_id
        )
    except UserAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this telegram_id already exists"
        )

@router.get("/api/v1/users/{user_id}", response_model=UserResponse)
def get_user(user_id: str, db: Session = Depends(get_db)):
    service = UserService(db)
    try:
        return service.get_user(user_id)
    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

@router.put("/api/v1/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: str,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    x_user_id: str = Header(..., description="External ID of the authenticated user"),
    x_user_role: str = Header(..., description="Role of the authenticated user")
):
    service = UserService(db)
    try:
        return service.update_user(
            external_id=user_id,
            current_user_id=x_user_id,
            current_user_role=x_user_role,
            update_data=user_data
        )
    except PermissionDeniedError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to update this profile"
        )
    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

@router.patch("/api/v1/users/{user_id}/status", response_model=UserResponse)
def update_user_status(
    user_id: str,
    status_data: UserStatusUpdate,
    db: Session = Depends(get_db),
    x_user_role: str = Header(..., description="Role of the authenticated user")
):
    service = UserService(db)
    try:
        return service.update_status(
            external_id=user_id,
            current_user_role=x_user_role,
            new_status=status_data.status
        )
    except PermissionDeniedError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can change user status"
        )
    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

@router.delete("/api/v1/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    x_user_id: str = Header(..., description="External ID of the authenticated user"),
    x_user_role: str = Header(..., description="Role of the authenticated user")
):
    service = UserService(db)
    try:
        service.delete_user(
            external_id=user_id,
            current_user_id=x_user_id,
            current_user_role=x_user_role
        )
        return None # 204 No content
    except PermissionDeniedError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to delete this profile"
        )
    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

@router.get("/status")
def get_status():
    return {"status": "OK"}