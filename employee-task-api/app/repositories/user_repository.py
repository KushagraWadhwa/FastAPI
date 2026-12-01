from sqlalchemy.orm import Session
from app.models.user import User
from sqlalchemy import select

class UserRepository:
    def __init__(self, db: Session):
        # self._users: dict[int, dict[str, Any]] = {}
        # self._next_id: int = 1
        self.db = db

    def create_user(self, data: dict) -> User:
        user = User(**data)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_user(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_all_users(self) -> list[User]:
        statement = select(User).order_by(User.id)
        return list(self.db.scalars(statement).all())

    def update_user(self, user_id: int, data: dict) -> User | None:
        user = self.get_user(user_id)
        if not user:
            return None

        for field, value in data.items():
            setattr(user, field, value)

        self.db.commit()
        self.db.refresh(user)
        return user

    def delete_user(self, user_id: int) -> bool:
        user = self.get_user(user_id)
        
        if user is None:
            return False

        self.db.delete(user)
        self.db.commit()

        return True

    def get_user_by_email(self, email: str) -> dict | None:
        statement = select(User).where(User.email==email)

        return self.db.scalar(statement)