from sqlalchemy.orm import Session
from app.user_repository import UserRepository
from app.models import User
from app.exceptions import UserAlreadyExistsError, UserNotFoundError, PermissionDeniedError, UserBlockedError
from app.security import get_password_hash
from app.schemas import UserUpdate
from app.events import publish_user_deleted

class UserService:
    def __init__(self, db: Session):
        self.repository = UserRepository(db)

    def create_user(self, username: str, password: str, telegram_id: int | None = None) -> User:
        if telegram_id is not None:
            existing = self.repository.get_by_telegram_id(telegram_id)
            if existing:
                raise UserAlreadyExistsError()
        
        hashed_pwd = get_password_hash(password)
        return self.repository.create(username=username, hashed_password=hashed_pwd, telegram_id=telegram_id)

    def get_user(self, external_id: str) -> User:
        user = self.repository.get_by_id(external_id)
        if user is None:
            raise UserNotFoundError()
        return user

    def update_user(
            self,
            external_id: str,
            current_user_id: str,
            current_user_role: str,
            update_data: UserUpdate
    ) -> User:
        if current_user_role != "admin" and external_id != current_user_id:
            raise PermissionDeniedError()
        
        user = self.repository.get_by_id(external_id)
        if not user:
            raise UserNotFoundError

        data_to_update = update_data.model_dump(exclude_unset=True)
        if "password" in data_to_update:
            data_to_update["hashed_password"] = get_password_hash(data_to_update.pop("password"))

        return self.repository.update(user, data_to_update)

    def update_status(self, external_id: str, current_user_role: str, new_status: str) -> User:
        if current_user_role != "admin":
            raise PermissionDeniedError()

        user = self.repository.get_by_id(external_id)
        if not user:
            raise UserNotFoundError()

        return self.repository.update(user, {"status": new_status})

    def delete_user(self, external_id: str, current_user_id: str, current_user_role: str) -> None:
        if current_user_role != "admin" and external_id != current_user_id:
            raise PermissionDeniedError()

        user = self.repository.get_by_id(external_id)
        if not user:
            raise UserNotFoundError()

        self.repository.update(user, {"status": "DELETED"})

        self.repository.revoke_all_tokens(user.id)

        publish_user_deleted(user.external_id)