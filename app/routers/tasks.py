from fastapi import APIRouter, Response
from typing import Annotated
from fastapi import Query

from app.models import Task
from app.repositories import get_record, remove, save_task, list_tasks
from app.routers.dependencies import DbSession, ItemId
from app.schemas import TaskCreateSchema, TaskResponseSchema, TaskUpdateSchema, TaskStatus

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskResponseSchema])
async def list_all(
    session: DbSession,
    status: TaskStatus | None = None,
    page: Annotated[int, Query(ge=1, le=2**31 - 1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return await list_tasks(session, status, page, size)


@router.post("", response_model=TaskResponseSchema, status_code=201)
async def create(data: TaskCreateSchema, session: DbSession):
    return await save_task(session, data)


@router.get("/{id}", response_model=TaskResponseSchema)
async def get(id: ItemId, session: DbSession):
    return await get_record(session, Task, id)


@router.put("/{id}", response_model=TaskResponseSchema)
async def replace(id: ItemId, data: TaskUpdateSchema, session: DbSession):
    item = await get_record(session, Task, id)
    return await save_task(session, data, item)


@router.delete("/{id}", status_code=204)
async def delete(id: ItemId, session: DbSession) -> Response:
    await remove(session, Task, id)
    return Response(status_code=204)
