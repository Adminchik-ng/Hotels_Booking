import logging
from datetime import datetime, timezone, timedelta

import jwt
from fastapi import Response
from pwdlib import PasswordHash

from src.config import settings
from src.exception import (
    ObjectAlreadyExistsException,
    IncorrectPasswordException,
    UserAlreadyExistsException, UserNotFoundException, ExpiredJWTTokenException, InvalidTokenException,
)
from src.repositories.users import UsersRepository
from src.schemas.users import UserRequestAdd, UserAdd, UserLogin
from src.services.base import BaseService

logger = logging.getLogger(__name__)


class AuthService(BaseService):
    pwd_context = PasswordHash.recommended()

    def __init__(
            self,
            users_repo: UsersRepository,
    ):
        self.users = users_repo

    async def login_user(self, data: UserLogin, response: Response):
        logger.debug("AuthService.login_user called with user_email=%s", data.email)
        user = await self.users.get_user_with_hashed_password(email=data.email)
        if not self.verify_password(data.password, user.hashed_password):
            logger.warning('AuthService: Incorrect password for user_email=%s', data.email)
            raise IncorrectPasswordException
        access_token = self.create_access_token({"user_id": user.id})
        response.set_cookie("access_token", access_token)
        logger.debug("AuthService: Successfully login for user_email=%s", data.email)
        return access_token

    async def register_user(self, data: UserRequestAdd):
        logger.debug("AuthService.register_user called with user_email=%s", data.email)
        hashed_password = self.hash_password(data.password)
        new_user_data = UserAdd(
            email=data.email,
            first_name=data.first_name,
            last_name=data.last_name,
            hashed_password=hashed_password,
        )
        try:
            await self.users.add(new_user_data)
            logger.info("AuthService: Successfully registered for user_email=%s", data.email)
        except ObjectAlreadyExistsException:  # noqa: E722
            logger.warning("AuthService: User with email=%s already exists", data.email)
            raise UserAlreadyExistsException

    async def get_me(self, user_id: UserAdd):
        logger.debug("AuthService.get_me called with user_email=%s", user_id.email)
        res = await self.users.get_one_or_none(id=user_id)
        if res is None:
            logger.error("AuthService: User with email=%s not found", user_id.email)
            raise UserNotFoundException
        logger.info("AuthService: Successfully got data for user with email=%s", user_id.email)
        return res

    def verify_password(self, plain_password, hashed_password):
        logger.debug('AuthService.verify_password called')
        return self.pwd_context.verify(plain_password, hashed_password)

    def hash_password(self, password):
        logger.debug('AuthService.hash_password called')
        return self.pwd_context.hash(password)

    def create_access_token(self, data: dict) -> str:
        logger.debug('AuthService.create_access_token called')
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
        )
        logger.info("AuthService: Access token created")
        return encoded_jwt

    def decode_token(self, token: str) -> dict:
        logger.debug('AuthService.decode_token called')
        try:
            decoded = jwt.decode(
                token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
            )
            logger.debug("AuthService: Token decoded successfully")
            return decoded
        except jwt.ExpiredSignatureError:
            logger.warning("AuthService: Token expired")
            raise ExpiredJWTTokenException
        except jwt.InvalidTokenError as e:
            logger.error("AuthService: Invalid token: %s", e)
            raise InvalidTokenException
