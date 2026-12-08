from typing import Annotated

from fastapi import Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session

DbSession = Annotated[AsyncSession, Depends(get_session)]
ItemId = Annotated[int, Path(ge=1, le=2**31 - 1)]
