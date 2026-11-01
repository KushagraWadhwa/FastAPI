from app.core.exceptions import NotFoundError
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository


class TaskService:
    def __init__(self, task_repository: TaskRepository, user_repository: UserRepository):
        self.task_repository: TaskRepository = task_repository
        self.user_repository: UserRepository = user_repository

    def create_task(self, data: dict) -> dict:
        assigned_to = data.get("assigned_to")

        if assigned_to is not None:
            user = self.user_repository.get_user(assigned_to)

            if user is None:
                raise NotFoundError("User not found")

        return self.task_repository.create(data)

    def get_tasks(self, user_id: int | None = None) -> list[dict]:
        return self.task_repository.get_task_by_assignee(user_id)

    def get_task(self, task_id: int) -> dict:
        task = self.task_repository.get_task_by_id(task_id)

        if task is None:
            raise NotFoundError("Task not found")

        return task

    def delete_task(self, task_id: int) -> None:
        task = self.task_repository.get_task_by_id(task_id)

        if task is None:
            raise NotFoundError("Task not found")

        deleted = self.task_repository.delete_task(task_id)
        if not deleted:
            raise NotFoundError("Task not found")

    def update_task(self, task_id: int, data: dict) -> dict:
        task = self.task_repository.get_task_by_id(task_id)

        if task is None:
            raise NotFoundError("Task not found")

        assigned_to = data.get("assigned_to")
        if assigned_to is not None:
            user = self.user_repository.get_user(assigned_to)
            if user is None:
                raise NotFoundError("User not found")

        updated_task = self.task_repository.update_task(task_id, data)
        if updated_task is None:
            raise NotFoundError("Task not found")

        return updated_task
        