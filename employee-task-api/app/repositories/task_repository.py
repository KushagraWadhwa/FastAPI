from sqlalchemy.orm import Session
from app.models.task import Tasks
from sqlalchemy import select
from app.models.user import User

class TaskRepository:
    def __init__(self, db: Session):
        # self._tasks: dict[int, dict[str, Any]] = {}
        # self._next_id = 1
        self.db = db

    def create(self, data: dict) -> Tasks:
        task = Tasks(**data)
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)

        return task

    def get_all(self) -> list[Tasks]:
        statement = select(Tasks).order_by(Tasks.id)
        return list(self.db.scalars(statement).all())

    def get_task_by_id(self, task_id: int) -> Tasks | None:
        return self.db.get(Tasks, task_id)

    def get_task_by_assignee(self, user_id: int | None = None) -> list[Tasks]:
        statement = select(Tasks).where(Tasks.assigned_to == user_id)
        return list(self.db.scalars(statement.order_by(Tasks.id)).all())

    def update_task(self, task_id: int, data: dict) -> Tasks | None:
        task = self.get_task_by_id(task_id)

        if task is None:
            return None

        for field, value in data.items():
            setattr(task, field, value)

        self.db.commit()
        self.db.refresh(task)
        
        return task

    def delete_task(self, task_id: int) -> bool:
        task = self.get_task_by_id(task_id)

        if task is None:
            return False
    
        self.db.delete(task)
        self.db.commit()
    
        return True

    def get_tasks_by_department(self, department: str) -> list[Tasks]:
        statement = (
            select(Tasks)
            .join(User, Tasks.assigned_to == User.id)
            .where(User.department == department)
            .order_by(Tasks.id)
        )
        return list(self.db.scalars(statement).all())
