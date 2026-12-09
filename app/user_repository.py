from sqlalchemy.orm import Session
from app.models import User, RefreshToken

class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: str) -> User | None:
        return self.db.query(User).filter(User.external_id == user_id).first()

    def get_by_pk(self, pk: int) -> User | None:
        return self.db.query(User).filter(User.id == pk).first()

    def get_by_telegram_id(self, telegram_id: int) -> User | None:
        return self.db.query(User).filter(User.telegram_id == telegram_id).first()

    def get_by_username(self, username: str) -> User | None:
        return self.db.query(User).filter(User.username == username).first()

    def update(self, db_user: User, update_data: dict) -> User:
        for key, value in update_data.items():
            setattr(db_user, key, value)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def create(self, username: str, hashed_password: str, telegram_id: int | None = None) -> User:
        db_user = User(
            username=username,
            hashed_password=hashed_password,
            telegram_id=telegram_id
        )

        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def revoke_all_tokens(self, user_id: int):
            self.db.query(RefreshToken).filter(
                RefreshToken.user_id == user_id,
                RefreshToken.is_revoked == False
            ).update({"is_revoked": True})
            self.db.commit()