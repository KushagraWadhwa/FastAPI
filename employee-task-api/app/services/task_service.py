from app.core.exceptions import NotFoundError, AuthorizationError
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.models.user import User
from app.models.task import Tasks

class TaskService:
    def __init__(self, task_repository: TaskRepository, user_repository: UserRepository):
        self.task_repository: TaskRepository = task_repository
        self.user_repository: UserRepository = user_repository

    def create_task(self, data: dict, current_user: User) -> dict:
        if current_user.role not in ("ADMIN", "MANAGER"):
            raise AuthorizationError("Insufficient permissions")
            
        assigned_to = data.get("assigned_to")

        if current_user.role == "MANAGER":
            if current_user.department is None or assigned_to is None:
                raise AuthorizationError(
                    "Managers must assign tasks to a user in their department"
                )

        if assigned_to is not None:
            assignee = self.user_repository.get_user(assigned_to)

            if assignee is None:
                raise NotFoundError("User not found")

            if (
                current_user.role == "MANAGER"
                and assignee.department != current_user.department
            ):
                raise AuthorizationError(
                    "Managers can assign tasks only within their department"
                )

        return self.task_repository.create(data)

    def get_tasks(self, current_user: User) -> list[Tasks]:
        if current_user.role == "ADMIN":
            return self.task_repository.get_all() 

        if current_user.role == "MANAGER":
            if current_user.department is None:
                return []
            return self.task_repository.get_tasks_by_department(
                current_user.department
            )

        if current_user.role == "EMPLOYEE":
            return self.task_repository.get_task_by_assignee(current_user.id)

        raise AuthorizationError("Insufficient permissions")

    def get_task(self, task_id: int, current_user: User) -> dict:
        task = self.task_repository.get_task_by_id(task_id)

        if task is None:
            raise NotFoundError("Task not found")

        if current_user.role == "ADMIN":
            return task
        elif current_user.role == "EMPLOYEE":
            if task.assigned_to == current_user.id:
                return task
        elif current_user.role == "MANAGER":
            if current_user.department is not None and task.assigned_to is not None:
                assignee = self.user_repository.get_user(task.assigned_to)
                if assignee is not None and assignee.department == current_user.department:
                    return task

        raise AuthorizationError("Permission issues")

    def delete_task(self, task_id: int) -> None:
        task = self.task_repository.get_task_by_id(task_id)

        if task is None:
            raise NotFoundError("Task not found")

        deleted = self.task_repository.delete_task(task_id)
        if not deleted:
            raise NotFoundError("Task not found")

    def update_task(
        self,
        task_id: int,
        data: dict,
        current_user: User,
    ) -> Tasks:
        task = self.task_repository.get_task_by_id(task_id)

        if task is None:
            raise NotFoundError("Task not found")

        if current_user.role == "ADMIN":
            pass
        elif current_user.role == "MANAGER":
            if current_user.department is None or task.assigned_to is None:
                raise AuthorizationError("Insufficient permissions")

            current_assignee = self.user_repository.get_user(task.assigned_to)
            if (
                current_assignee is None
                or current_assignee.department != current_user.department
            ):
                raise AuthorizationError("Insufficient permissions")
        elif current_user.role == "EMPLOYEE":
            if task.assigned_to != current_user.id:
                raise AuthorizationError("Insufficient permissions")

            if not data.keys() <= {"status"}:
                raise AuthorizationError(
                    "Employees can update only task status"
                )
        else:
            raise AuthorizationError("Insufficient permissions")

        if "assigned_to" in data:
            assigned_to = data["assigned_to"]

            if assigned_to is None:
                if current_user.role == "MANAGER":
                    raise AuthorizationError(
                        "Managers cannot unassign tasks"
                    )
            else:
                assignee = self.user_repository.get_user(assigned_to)
                if assignee is None:
                    raise NotFoundError("User not found")

                if (
                    current_user.role == "MANAGER"
                    and assignee.department != current_user.department
                ):
                    raise AuthorizationError(
                        "Managers can assign tasks only within their department"
                    )

        updated_task = self.task_repository.update_task(task_id, data)
        if updated_task is None:
            raise NotFoundError("Task not found")

        return updated_task