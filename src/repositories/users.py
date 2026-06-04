import logging

from asyncpg.exceptions import UniqueViolationError
from pydantic import BaseModel, EmailStr
from sqlalchemy import insert, select
from sqlalchemy.exc import IntegrityError, NoResultFound

from src.exception import ObjectAlreadyExistsException, UserNotFoundException
from src.models.users import UsersOrm
from src.repositories.base import BaseRepository
from src.repositories.mappers.mappers import UserDataMapper
from src.schemas.users import User, UserWithHashedPassword

logger = logging.getLogger(__name__)


class UsersRepository(BaseRepository):
    model = UsersOrm
    mapper = UserDataMapper

    async def add(self, add_data: BaseModel):
        logger.debug('UsersRepository.add called')
        try:
            add_hotel_stmt = (
                insert(self.model).values(**add_data.model_dump()).returning(self.model)
            )
            result = await self.session.execute(add_hotel_stmt)
            item = result.scalars().one()
            return self.mapper.map_to_domain_entity(item)
        except IntegrityError as e:
            logger.error(
                f"UsersRepository: Failed to add data to DB, input data: {add_data}, error type: {type(e.orig.__cause__)=}"
            )
            if isinstance(e.orig.__cause__, UniqueViolationError):
                raise ObjectAlreadyExistsException() from e
            else:
                logger.error(
                    f"UsersRepository: Unknown error, input data: {add_data}, error type: {type(e.orig.__cause__)=}"
                )
                raise e

    async def get_user_with_hashed_password(self, email: EmailStr) -> User:
        logger.debug('UsersRepository.get_user_with_hashed_password called')
        query = select(self.model).filter_by(email=email)
        result = await self.session.execute(query)
        try:
            item = result.scalars().one()
        except NoResultFound as e:
            logger.error('UsersRepository: User not found')
            raise UserNotFoundException from e
        return UserWithHashedPassword.model_validate(item)
