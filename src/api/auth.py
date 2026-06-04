import logging

from fastapi import APIRouter, Response

from src.api.dependencies import UserIdDep, AuthServiceDep
from src.schemas.auth import TokenResponse, StatusResponse
from src.schemas.users import UserRequestAdd, UserLogin, User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["аутентификация и авторизация"])


@router.post("/login", response_model=TokenResponse)
async def login_user(data: UserLogin, response: Response, auth_service: AuthServiceDep):
    logger.info("Login attempt for user: %s", data.email)
    access_token = await auth_service.login_user(data=data, response=response)
    logger.info("Successfully logged in user: %s", data.email)
    return TokenResponse(access_token=access_token)


@router.post("/register", response_model=StatusResponse)
async def register_user(data: UserRequestAdd, auth_service: AuthServiceDep):
    logger.info("Register user: %s %s", data.first_name, data.last_name)
    await auth_service.register_user(data=data)
    logger.info("Successfully registered user: %s %s", data.first_name, data.last_name)
    return StatusResponse(status="ok")


@router.get("/me", response_model=User)
async def get_me(user_id: UserIdDep, auth_service: AuthServiceDep):
    logger.info("Get me for user: %s", user_id)
    res = await auth_service.get_me(user_id=user_id)
    logger.info("Successfully got me for user: %s", user_id)
    return res


@router.delete("/logout", response_model=StatusResponse)
async def logout_user(response: Response):
    logger.info("Logout attempt")
    response.delete_cookie("access_token")
    logger.info("Successfully logout")
    return StatusResponse(status="ok")
