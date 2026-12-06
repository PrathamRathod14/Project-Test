from typing import Annotated, Literal, TypedDict

from fastapi import Depends, FastAPI, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import make_engine
from .models import Category, Task

Priority = Literal["low", "medium", "high"]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
Description = Annotated[str, StringConstraints(max_length=4000)]
CategoryId = Annotated[int, Field(gt=0)]


class NewTask(BaseModel):
    title: Title
    description: Description = ""
    priority: Priority = "medium"
    category_id: CategoryId | None = None


class TaskUpdate(TypedDict, total=False):
    title: Title
    description: Description
    priority: Priority
    completed: bool
    category_id: CategoryId | None


class CategoryName(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class CategoryView(CategoryName):
    model_config = ConfigDict(from_attributes=True)

    id: int


class TaskView(NewTask):
    model_config = ConfigDict(from_attributes=True)

    id: int
    completed: bool


def require_category(session: Session, category_id: int) -> Category:
    category = session.get(Category, category_id)
    if category is None:
        raise HTTPException(404, "Category not found.")
    return category


def require_task(session: Session, task_id: int) -> Task:
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(404, "Task not found.")
    return task


def commit_or_conflict(session: Session, message: str) -> None:
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(409, message) from error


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
        if payload.category_id is not None:
            require_category(session, payload.category_id)
        task = Task(**payload.model_dump())
        session.add(task)
        commit_or_conflict(session, "The selected category is no longer available.")
        return TaskView.model_validate(task)

    @app.patch("/api/tasks/{task_id}")
    def update_task(task_id: int, payload: TaskUpdate, session: Session = Depends(get_session)) -> TaskView:
        task = require_task(session, task_id)
        category_id = payload.get("category_id")
        if category_id is not None:
            require_category(session, category_id)
        for field, value in payload.items():
            setattr(task, field, value)
        commit_or_conflict(session, "The selected category is no longer available.")
        return TaskView.model_validate(task)

    @app.delete("/api/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_task(task_id: int, session: Session = Depends(get_session)) -> Response:
        session.delete(require_task(session, task_id))
        session.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    @app.get("/api/categories")
    def list_categories(session: Session = Depends(get_session)) -> list[CategoryView]:
        return [
            CategoryView.model_validate(category)
            for category in session.scalars(select(Category).order_by(Category.name, Category.id))
        ]

    @app.post("/api/categories", status_code=status.HTTP_201_CREATED)
    def create_category(payload: CategoryName, session: Session = Depends(get_session)) -> CategoryView:
        category = Category(name=payload.name)
        session.add(category)
        commit_or_conflict(session, "A category with this name already exists.")
        return CategoryView.model_validate(category)

    @app.patch("/api/categories/{category_id}")
    def rename_category(
        category_id: int, payload: CategoryName, session: Session = Depends(get_session)
    ) -> CategoryView:
        category = require_category(session, category_id)
        category.name = payload.name
        commit_or_conflict(session, "A category with this name already exists.")
        return CategoryView.model_validate(category)

    @app.delete("/api/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_category(category_id: int, session: Session = Depends(get_session)) -> Response:
        session.delete(require_category(session, category_id))
        session.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return app
