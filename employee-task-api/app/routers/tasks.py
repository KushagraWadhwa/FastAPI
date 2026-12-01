from fastapi import APIRouter, Depends, Response, status

from app.core.dependencies import get_task_service, require_roles, get_current_user
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate
from app.models.user import User
from app.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    task: TaskCreate,
    current_user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    return service.create_task(task.model_dump(), current_user)


@router.get("", response_model=list[TaskResponse])
def get_tasks(
    current_user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    return service.get_tasks(current_user)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    return service.get_task(task_id, current_user)


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task: TaskUpdate,
    current_user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    update_data = task.model_dump(exclude_unset=True)
    return service.update_task(task_id, update_data, current_user)


@router.patch("/{task_id}", response_model=TaskResponse)
def patch_task(
    task_id: int,
    task: TaskUpdate,
    current_user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    update_data = task.model_dump(exclude_unset=True)
    return service.update_task(task_id, update_data, current_user)

@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("ADMIN"))]
)
def delete_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
):
    service.delete_task(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)