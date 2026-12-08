from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from app.models import Project, Task, User
from app.security import hash_password


async def get_record(session, model, item_id):
    options = (selectinload(Task.assignees),) if model is Task else ()
    item = await session.get(model, item_id, options=options)
    if item is None:
        raise HTTPException(404, "Запись не найдена.")
    return item


async def save(session, item, conflict):
    try:
        session.add(item)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(409, conflict) from None
    return item


async def remove(session, model, item_id):
    try:
        result = await session.execute(delete(model).where(model.id == item_id))
        if not result.rowcount:
            raise HTTPException(404, "Запись не найдена.")
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(409, "Запись используется другими объектами.") from None


async def save_user(session, data, item=None):
    if item is None:
        item = User()
    item.name = data.name
    item.email = str(data.email).casefold()
    if data.password is not None:
        item.hashed_password = await hash_password(data.password.get_secret_value())
    return await save(session, item, "Email уже используется.")


async def save_project(session, data, item=None):
    await get_record(session, User, data.owner_id)
    if item is None:
        item = Project()
    item.title = data.title
    item.description = data.description
    item.owner_id = data.owner_id
    return await save(session, item, "Не удалось сохранить проект.")


async def save_task(session, data, item=None):
    await get_record(session, Project, data.project_id)
    ids = set(data.assignee_ids)
    assignees = []
    if ids:
        assignees = list(await session.scalars(select(User).where(User.id.in_(ids)).order_by(User.id)))
        if len(assignees) != len(ids):
            raise HTTPException(404, "Один или несколько исполнителей не найдены.")
    if item is None:
        item = Task()
    item.title = data.title
    item.description = data.description
    item.status = data.status
    item.project_id = data.project_id
    item.assignees = assignees
    return await save(session, item, "Не удалось сохранить задачу.")


async def list_tasks(session, status, page, size):
    query = select(Task).options(selectinload(Task.assignees))
    if status is not None:
        query = query.where(Task.status == status)
    query = query.order_by(Task.id).offset((page - 1) * size).limit(size)
    return list(await session.scalars(query))
