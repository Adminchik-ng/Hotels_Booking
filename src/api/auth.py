from fastapi import APIRouter, Response

from src.api.dependencies import UserIdDep, DBDep
from src.exception import (
    UserNotFoundHTTPException,
    UserNotFoundException,
    IncorrectPasswordException,
    IncorrectPasswordHTTPException,
    UserAlreadyExistsException,
    UserAlreadyExistsHTTPException,
)
from src.schemas.users import UserRequestAdd, UserLogin
from src.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["аутентификация и авторизация"])


@router.post("/login")
async def login_user(data: UserLogin, response: Response, db: DBDep):
    try:
        access_token = await AuthService(db).login_user(data=data, response=response)
        return {"access_token": access_token}
    except UserNotFoundException as e:
        raise UserNotFoundHTTPException from e
    except IncorrectPasswordException as e:
        raise IncorrectPasswordHTTPException from e


@router.post("/register")
async def register_user(data: UserRequestAdd, db: DBDep):
    try:
        await AuthService(db).register_user(data=data)
    except UserAlreadyExistsException as e:  # noqa: E722
        raise UserAlreadyExistsHTTPException from e


@router.get("/me")
async def get_me(user_id: UserIdDep, db: DBDep):
    return await AuthService(db).get_me(user_id=user_id)


@router.delete("/logout")
async def logout_user(response: Response):
    response.delete_cookie("access_token")
    return {"status": "ok"}
