from fastapi import APIRouter, Response
from sqlalchemy import select

from app.models import Project
from app.repositories import get_record, remove, save_project
from app.routers.dependencies import DbSession, ItemId
from app.schemas import ProjectCreateSchema, ProjectResponseSchema, ProjectUpdateSchema

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[ProjectResponseSchema])
async def list_all(session: DbSession):
    return list(await session.scalars(select(Project).order_by(Project.id)))


@router.post("", response_model=ProjectResponseSchema, status_code=201)
async def create(data: ProjectCreateSchema, session: DbSession):
    return await save_project(session, data)


@router.get("/{id}", response_model=ProjectResponseSchema)
async def get(id: ItemId, session: DbSession):
    return await get_record(session, Project, id)


@router.put("/{id}", response_model=ProjectResponseSchema)
async def replace(id: ItemId, data: ProjectUpdateSchema, session: DbSession):
    item = await get_record(session, Project, id)
    return await save_project(session, data, item)


@router.delete("/{id}", status_code=204)
async def delete(id: ItemId, session: DbSession) -> Response:
    await remove(session, Project, id)
    return Response(status_code=204)
