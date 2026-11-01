from copy import deepcopy
from datetime import datetime, timezone
from typing import Any

class UserRepository:
    def __init__(self):
        self._users: dict[int, dict[str, Any]] = {}
        self._next_id: int = 1

    def create_user(self, data: dict) -> dict:
        user = {
            "id": self._next_id,
            **data,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        }

        self._users[self._next_id] = user
        self._next_id += 1

        return deepcopy(user)

    def get_user(self, user_id: int) -> dict | None:
        user = self._users.get(user_id)
        return deepcopy(user) if user else None

    def get_all_users(self) -> list[dict]:
        return [deepcopy(user) for user in self._users.values()]

    def update_user(self, user_id: int, data: dict) -> dict | None:
        user = self._users.get(user_id)
        if not user:
            return None

        user.update(data)
        user["updated_at"] = datetime.now(timezone.utc)
        return deepcopy(user)

    def delete_user(self, user_id: int) -> bool:
        if user_id in self._users:
            del self._users[user_id]
            return True
        return False

    def get_user_by_email(self, email: str) -> dict | None:
        for user in self._users.values():
            if user["email"] == email:
                return deepcopy(user)
        return None