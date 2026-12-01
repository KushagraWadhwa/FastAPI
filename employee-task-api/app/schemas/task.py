from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, model_validator

class TaskStatus(str, Enum):
    pending = "pending"
    in_progress = "in_progress"
    completed = "completed"


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=2, max_length=200, description="Task title")
    description: str | None = Field(
        default=None, max_length=500, description="Task description"
    )
    status: TaskStatus = Field(default=TaskStatus.pending, description="Task status")
    assigned_to: int | None = Field(default=None, ge=1, description="Assigned user ID")
    due_date: datetime | None = Field(default=None, description="Task due date")


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    status: TaskStatus | None = None
    assigned_to: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_non_nullable_fields(self):
        for field in ("title", "status"):
            if (
                field in self.model_fields_set
                and getattr(self, field) is None
            ):
                raise ValueError(f"{field} cannot be null")

        return self


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    title: str
    description: str | None = None
    status: TaskStatus
    assigned_to: int | None = None
    due_date: datetime | None = None
    created_at: datetime
    updated_at: datetime