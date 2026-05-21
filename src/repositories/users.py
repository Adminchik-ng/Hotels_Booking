import logging

from asyncpg.exceptions import UniqueViolationError
from pydantic import BaseModel, EmailStr
from sqlalchemy import insert, select
from sqlalchemy.exc import IntegrityError

from src.exception import ObjectAlreadyExistsException
from src.models.users import UsersOrm
from src.repositories.base import BaseRepository
from src.repositories.mappers.mappers import UserDataMapper
from src.schemas.users import User, UserWithHashedPassword


class UsersRepository(BaseRepository):
    model = UsersOrm
    mapper = UserDataMapper

    async def add(self, add_data: BaseModel):
        try:
            add_hotel_stmt = (
                insert(self.model).values(**add_data.model_dump()).returning(self.model)
            )
            result = await self.session.execute(add_hotel_stmt)
            item = result.scalars().one()
            return self.mapper.map_to_domain_entity(item)
        except IntegrityError as e:
            logging.error(
                f"Не удалось добавить данные в БД, входные данные: {add_data}, тип ошибки: {type(e.orig.__cause__)=}"
            )
            if isinstance(e.orig.__cause__, UniqueViolationError):
                raise ObjectAlreadyExistsException() from e
            else:
                logging.error(
                    f"Неизвестная ошибка, входные данные: {add_data}, тип ошибки: {type(e.orig.__cause__)=}"
                )
                raise e

    async def get_user_with_hashed_password(self, email: EmailStr) -> User:
        query = select(self.model).filter_by(email=email)
        result = await self.session.execute(query)
        item = result.scalars().one()
        return UserWithHashedPassword.model_validate(item)
