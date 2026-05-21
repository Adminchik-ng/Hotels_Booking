from datetime import datetime, timezone, timedelta

import jwt
from fastapi import Response
from pwdlib import PasswordHash

from src.config import settings
from src.exception import (
    ObjectAlreadyExistsException,
    UserNotFoundException,
    IncorrectPasswordException,
    UserAlreadyExistsException,
)
from src.schemas.users import UserRequestAdd, UserAdd, UserLogin
from src.services.base import BaseService


class AuthService(BaseService):
    pwd_context = PasswordHash.recommended()

    async def login_user(self, data: UserLogin, response: Response):
        user = await self.db.users.get_user_with_hashed_password(email=data.email)
        if not user:
            raise UserNotFoundException
        if not AuthService().verify_password(data.password, user.hashed_password):
            raise IncorrectPasswordException
        access_token = AuthService().create_access_token({"user_id": user.id})
        response.set_cookie("access_token", access_token)
        return access_token

    async def register_user(self, data: UserRequestAdd):

        hashed_password = self.hash_password(data.password)
        new_user_data = UserAdd(
            email=data.email,
            first_name=data.first_name,
            last_name=data.last_name,
            hashed_password=hashed_password,
        )
        try:
            await self.db.users.add(new_user_data)
            await self.db.commit()
            return {"status": "ok"}
        except ObjectAlreadyExistsException:  # noqa: E722
            raise UserAlreadyExistsException

    async def get_me(self, user_id: UserAdd):
        return await self.db.users.get_one_or_none(id=user_id)

    def verify_password(self, plain_password, hashed_password):
        return self.pwd_context.verify(plain_password, hashed_password)

    def hash_password(self, password):
        return self.pwd_context.hash(password)

    def create_access_token(self, data: dict) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
        )
        return encoded_jwt

    def decode_token(self, token: str) -> dict:
        return jwt.decode(
            token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
        )
