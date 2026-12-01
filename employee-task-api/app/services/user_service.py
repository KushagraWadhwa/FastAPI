from app.core.exceptions import ConflictError, NotFoundError, AuthenticationError, AuthorizationError
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository

from app.core.security import hash_password, verify_password, hash_refresh_token, generate_refresh_token

from uuid import uuid4

from datetime import datetime, timezone, timedelta

class UserService:
    def __init__(self, user_repository: UserRepository, task_repository: TaskRepository, refresh_token_repository: RefreshTokenRepository):
        self.user_repository: UserRepository = user_repository
        self.task_repository: TaskRepository = task_repository
        self.refresh_token_repository: RefreshTokenRepository = refresh_token_repository

    def login(self, data: dict):
        email = data["email"]
        user = self.user_repository.get_user_by_email(email)
        if user is None:
            raise AuthenticationError("Invalid Credentials")

        auth = verify_password(data["password"], user.password_hash)

        if auth is False:
            raise AuthenticationError("Invalid Credentials")

        token = generate_refresh_token()
        token_hash = hash_refresh_token(token)

        self.refresh_token_repository.create({
            "user_id": user.id,
            "token_hash": token_hash,
            "family_id": uuid4().hex,
            "expires_at": datetime.now(timezone.utc) + timedelta(days=7),
        })

        self.refresh_token_repository.commit()

        return user, token

    def create_user(self, data: dict):
        email = data["email"]
        if self.user_repository.get_user_by_email(email):
            raise ConflictError("A user with this email already exists")
        
        user_data = data.copy()
        plain_password = user_data.pop("password")
        user_data["password_hash"] = hash_password(plain_password)

        return self.user_repository.create_user(user_data)

    def get_users(self) -> list[dict]:
        return self.user_repository.get_all_users()

    def get_user(self, user_id: int, current_user) -> dict:
        user = self.user_repository.get_user(user_id)
        
        if user is None:
            raise NotFoundError(f"User with id {user_id} not found")

        if current_user.role == "ADMIN":
            return user

        if current_user.role == "MANAGER":
            if(current_user.department is not None
               and current_user.department == user.department):
                return user

        if current_user.role == "EMPLOYEE" and current_user.id == user.id:
            return user
        
        raise AuthorizationError("Insufficient Permissions")

    def update_user(self, user_id: int, current_user, data: dict) -> dict:
        existing_user = self.user_repository.get_user(user_id)

        if existing_user is None:
            raise NotFoundError(f"User with ID {user_id} not found")

        if current_user.role == "ADMIN":
            pass
        elif (current_user.role == "EMPLOYEE"):
            if current_user.id != existing_user.id:
                raise AuthorizationError("Insufficient Permissions")
            if "department" in data:
                raise AuthorizationError("Employees cannot change department")
        else:
            raise AuthorizationError("Insufficient Permissions")

        new_email = data.get("email")
        if new_email and new_email != existing_user.email:
            email_conflict = self.user_repository.get_user_by_email(new_email)
            if email_conflict and email_conflict.id != user_id:
                raise ConflictError("A user with this email already exists")

        updated_user = self.user_repository.update_user(user_id, data)

        if updated_user is None:
            raise NotFoundError(f"User with ID {user_id} not found")

        return updated_user

    def delete_user(self, user_id: int) -> None:
        user = self.user_repository.get_user(user_id)
        if user is None:
            raise NotFoundError(f"User with ID {user_id} not found")

        assigned_tasks = self.task_repository.get_task_by_assignee(user_id)

        if assigned_tasks:
            raise ConflictError(
                "Cannot delete a user who has assigned tasks. "
                "Reassign or delete the tasks first."
            )

        self.user_repository.delete_user(user_id)

    def refresh(self, raw_token: str):
        token_hash = hash_refresh_token(raw_token)
        stored_token = self.refresh_token_repository.get_token(token_hash)

        if stored_token is None:
            raise AuthenticationError("Invalid Refresh Token")

        # A previously rotated token was reused: revoke its active family.
        if stored_token.revoked_at is not None:
            self.refresh_token_repository.revoke_family(stored_token.family_id)
            self.refresh_token_repository.commit()
            raise AuthenticationError("Refresh token reuse detected")

        expires_at = stored_token.expires_at
        # SQLite may return a naive datetime despite timezone=True.
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        
        if expires_at <= datetime.now(timezone.utc):
            raise AuthenticationError("Refresh token expired")

        user = self.user_repository.get_user(stored_token.user_id)
        if user is None:
            raise AuthenticationError("Invalid refresh token")

        new_raw_token = generate_refresh_token()
        new_token_hash = hash_refresh_token(new_raw_token)

        self.refresh_token_repository.revoke_token(token_hash)
        self.refresh_token_repository.create({
            "user_id": user.id,
            "token_hash": new_token_hash,
            "family_id": stored_token.family_id,
            "expires_at": datetime.now(timezone.utc) + timedelta(days=7)
        })

        self.refresh_token_repository.commit()
        return user, new_raw_token

    def logout(self, raw_token: str):
        token_hash = hash_refresh_token(raw_token)
        stored_token = self.refresh_token_repository.get_token(token_hash)

        if stored_token is None:
            raise AuthenticationError("Invalid Refresh Token")

        self.refresh_token_repository.revoke_family(stored_token.family_id)
        self.refresh_token_repository.commit()