from typing import Annotated

import jwt
from fastapi import Depends, Query, Request, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import async_session_maker
from src.repositories.bookings import BookingsRepository
from src.repositories.facilities import RoomsFacilitiesRepository, FacilitiesRepository
from src.repositories.hotels import HotelsRepository
from src.repositories.rooms import RoomsRepository
from src.repositories.users import UsersRepository
from src.services.auth import AuthService
from src.services.bookings import BookingService
from src.services.facilities import FacilityService
from src.services.hotels import HotelService
from src.services.rooms import RoomService


class PaginationParams(BaseModel):
    page: Annotated[
        int, Query(1, description="Номер страницы по-умолчанию = 1", ge=1)
    ]
    per_page: Annotated[
        int | None, Query(None, description="число отелей при ответе", ge=1, lt=30)
    ]


PaginationDep = Annotated[PaginationParams, Depends()]


async def get_db():
    db = async_session_maker()
    try:
        yield db
        await db.commit()
    except Exception:
        await db.rollback()
        raise
    finally:
        await db.close()


DBDep = Annotated[AsyncSession, Depends(get_db)]


async def get_hotels_repo(db: DBDep) -> HotelsRepository:
    return HotelsRepository(db)


async def get_rooms_repo(db: DBDep) -> RoomsRepository:
    return RoomsRepository(db)


async def get_users_repo(db: DBDep) -> UsersRepository:
    return UsersRepository(db)


async def get_bookings_repo(db: DBDep) -> BookingsRepository:
    return BookingsRepository(db)


async def get_rooms_facilities_repo(db: DBDep) -> RoomsFacilitiesRepository:
    return RoomsFacilitiesRepository(db)


async def get_facilities_repo(db: DBDep) -> FacilitiesRepository:
    return FacilitiesRepository(db)


HotelsRepoDep = Annotated[HotelsRepository, Depends(get_hotels_repo)]
RoomsRepoDep = Annotated[RoomsRepository, Depends(get_rooms_repo)]
BookingsRepoDep = Annotated[BookingsRepository, Depends(get_bookings_repo)]
RoomsFacilitiesRepoDep = Annotated[RoomsFacilitiesRepository, Depends(get_rooms_facilities_repo)]
FacilitiesRepoDep = Annotated[FacilitiesRepository, Depends(get_facilities_repo)]
UsersRepoDep = Annotated[UsersRepository, Depends(get_users_repo)]


async def get_hotel_service(
        hotels_repo: HotelsRepoDep,
) -> HotelService:
    return HotelService(hotels_repo=hotels_repo)


async def get_room_service(
        rooms_repo: RoomsRepoDep,
        rooms_facilities_repo: RoomsFacilitiesRepoDep,
        hotels_repo: HotelsRepoDep,
) -> RoomService:
    return RoomService(
        rooms_repo=rooms_repo,
        rooms_facilities_repo=rooms_facilities_repo,
        hotels_repo=hotels_repo,
    )


async def get_booking_service(
        bookings_repo: BookingsRepoDep,
        rooms_repo: RoomsRepoDep,
) -> BookingService:
    return BookingService(
        bookings_repo=bookings_repo,
        rooms_repo=rooms_repo,
    )


async def get_auth_service(
        users_repo: UsersRepoDep,
) -> AuthService:
    return AuthService(users_repo=users_repo)


async def get_facilities_service(
        facilities_repo: FacilitiesRepoDep,
) -> FacilityService:
    return FacilityService(facilities_repo=facilities_repo)


# Типы для сервисов
HotelServiceDep = Annotated[HotelService, Depends(get_hotel_service)]
RoomServiceDep = Annotated[RoomService, Depends(get_room_service)]
BookingServiceDep = Annotated[BookingService, Depends(get_booking_service)]
AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
FacilitiesServiceDep = Annotated[FacilityService, Depends(get_facilities_service)]

def get_token(request: Request) -> str:
    access_token = request.cookies.get("access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="Не предоставлен токен доступа")
    return access_token


def get_user_id(auth_service: AuthServiceDep, access_token: str = Depends(get_token)):
    try:
        data = auth_service.decode_token(access_token)
    except jwt.exceptions.DecodeError:
        raise HTTPException(status_code=401, detail="Неверный токен")
    except jwt.exceptions.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Токен истек")
    return data["user_id"]


UserIdDep = Annotated[int, Depends(get_user_id)]
