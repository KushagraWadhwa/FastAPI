from app.core.exceptions import ConflictError, NotFoundError
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository


class UserService:
    def __init__(self, user_repository: UserRepository, task_repository: TaskRepository):
        self.user_repository: UserRepository = user_repository
        self.task_repository: TaskRepository = task_repository

    def create_user(self, data: dict):
        email = data["email"]

        if self.user_repository.get_user_by_email(email):
            raise ConflictError("A user with this email already exists")

        return self.user_repository.create_user(data)

    def get_users(self) -> list[dict]:
        return self.user_repository.get_all_users()

    def get_user(self, user_id: int) -> dict:
        user = self.user_repository.get_user(user_id)

        if user is None:
            raise NotFoundError(f"User with id {user_id} not found")

        return user

    def update_user(self, user_id: int, data: dict) -> dict:
        existing_user = self.user_repository.get_user(user_id)

        if existing_user is None:
            raise NotFoundError(f"User with ID {user_id} not found")

        new_email = data.get("email")
        if new_email and new_email != existing_user["email"]:
            email_conflict = self.user_repository.get_user_by_email(new_email)
            if email_conflict and email_conflict["id"] != user_id:
                raise ConflictError("A user with this email already exists")

        updated_user = self.user_repository.update_user(user_id, data)

        if updated_user is None:
            raise NotFoundError(f"User with ID {user_id} not found")

        return updated_user

    def delete_user(self, user_id: int) -> None:
        self.get_user(user_id)

        assigned_tasks = self.task_repository.get_task_by_assignee(user_id)

        if assigned_tasks:
            raise ConflictError(
                "Cannot delete a user who has assigned tasks. "
                "Reassign or delete the tasks first."
            )

        self.user_repository.delete_user(user_id)