from typing import Annotated, Literal

from fastapi import Depends, FastAPI, status
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import make_engine
from .models import Task

Priority = Literal["low", "medium", "high"]


class NewTask(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
    description: Annotated[str, StringConstraints(max_length=4000)] = ""
    priority: Priority = "medium"


class TaskView(NewTask):
    model_config = ConfigDict(from_attributes=True)

    id: int
    completed: bool


def create_app(engine=None):
    if engine is None:
        engine = make_engine()
    app = FastAPI(title="Daymark")

    def get_session():
        with Session(engine) as session:
            yield session

    @app.get("/api/tasks")
    def list_tasks(session: Session = Depends(get_session)) -> list[TaskView]:
        return [TaskView.model_validate(task) for task in session.scalars(select(Task).order_by(Task.id.desc()))]

    @app.post("/api/tasks", status_code=status.HTTP_201_CREATED)
    def create_task(payload: NewTask, session: Session = Depends(get_session)) -> TaskView:
        task = Task(**payload.model_dump())
        session.add(task)
        session.commit()
        return TaskView.model_validate(task)

    return app
