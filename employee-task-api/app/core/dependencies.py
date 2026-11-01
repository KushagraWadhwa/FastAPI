from fastapi import Request

from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.services.task_service import TaskService
from app.services.user_service import UserService


def get_user_service(request: Request) -> UserService:
    return UserService(
        user_repository=request.app.state.user_repository,
        task_repository=request.app.state.task_repository,
    )


def get_task_service(request: Request) -> TaskService:
    return TaskService(
        task_repository=request.app.state.task_repository,
        user_repository=request.app.state.user_repository,
    )