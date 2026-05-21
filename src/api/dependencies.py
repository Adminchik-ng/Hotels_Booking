from typing import Annotated

import jwt
from fastapi import Depends, Query, Request, HTTPException
from pydantic import BaseModel

from src.database import async_session_maker
from src.services.auth import AuthService
from src.utils.db_manager import DBManager


class PaginationParams(BaseModel):
    page: Annotated[
        int | None, Query(1, description="Номер страницы по-умолчанию = 1", ge=1)
    ]
    per_page: Annotated[
        int | None, Query(None, description="число отелей при ответе", ge=1, lt=30)
    ]


PaginationDep = Annotated[PaginationParams, Depends()]


def get_token(request: Request) -> str:
    access_token = request.cookies.get("access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="Не предоставлен токен доступа")
    return access_token


def get_user_id(access_token: str = Depends(get_token)):
    try:
        data = AuthService().decode_token(access_token)
    except jwt.exceptions.DecodeError:
        raise HTTPException(status_code=401, detail="Неверный токен")
    return data["user_id"]


UserIdDep = Annotated[int, Depends(get_user_id)]


async def get_db():
    async with DBManager(session_factory=async_session_maker) as db:
        yield db


DBDep = Annotated[DBManager, Depends(get_db)]
