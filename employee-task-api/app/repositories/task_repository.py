from copy import deepcopy
from datetime import datetime, timezone
from typing import Any


class TaskRepository:
    def __init__(self):
        self._tasks: dict[int, dict[str, Any]] = {}
        self._next_id = 1

    def create(self, data: dict) -> dict:
        task = {
            "id": self._next_id,
            **data,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        }

        self._tasks[self._next_id] = task
        self._next_id += 1

        return deepcopy(task)

    def get_all(self) -> list[dict]:
        return [deepcopy(task) for task in self._tasks.values()]

    def get_task_by_id(self, task_id: int) -> dict | None:
        task = self._tasks.get(task_id)
        return deepcopy(task) if task is not None else None

    def get_task_by_assignee(self, user_id: int | None = None) -> list[dict]:
        if user_id is None:
            return [deepcopy(task) for task in self._tasks.values()]

        return [
            deepcopy(task)
            for task in self._tasks.values()
            if task.get("assigned_to") == user_id
        ]

    def update_task(self, task_id: int, data: dict) -> dict | None:
        task = self._tasks.get(task_id)

        if task is None:
            return None

        task.update(data)
        task["updated_at"] = datetime.now(timezone.utc)

        return deepcopy(task)

    def delete_task(self, task_id: int) -> bool:
        if task_id not in self._tasks:
            return False

        del self._tasks[task_id]

        return True



