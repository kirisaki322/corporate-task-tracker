from fastapi import APIRouter, Response
from sqlalchemy import select

from app.models import User
from app.repositories import get_record, remove, save_user
from app.routers.dependencies import DbSession, ItemId
from app.schemas import UserCreateSchema, UserResponseSchema, UserUpdateSchema

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserResponseSchema])
async def list_all(session: DbSession):
    return list(await session.scalars(select(User).order_by(User.id)))


@router.post("", response_model=UserResponseSchema, status_code=201)
async def create(data: UserCreateSchema, session: DbSession):
    return await save_user(session, data)


@router.get("/{id}", response_model=UserResponseSchema)
async def get(id: ItemId, session: DbSession):
    return await get_record(session, User, id)


@router.put("/{id}", response_model=UserResponseSchema)
async def replace(id: ItemId, data: UserUpdateSchema, session: DbSession):
    item = await get_record(session, User, id)
    return await save_user(session, data, item)


@router.delete("/{id}", status_code=204)
async def delete(id: ItemId, session: DbSession) -> Response:
    await remove(session, User, id)
    return Response(status_code=204)
