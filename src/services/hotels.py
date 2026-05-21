from datetime import date

from src.api.dependencies import PaginationDep
from src.exception import (
    check_date_from_is_after_than_date_to,
    RoomNotFoundException,
)
from src.schemas.hotels import HotelAdd, HotelPATCH, Hotel
from src.services.base import BaseService


class HotelService(BaseService):
    async def get_hotels(
        self,
        pagination: PaginationDep,
        date_from: date,
        date_to: date,
        location: str | None,
        title: str | None,
    ):
        per_page = pagination.per_page or 3

        check_date_from_is_after_than_date_to(date_from=date_from, date_to=date_to)

        return await self.db.hotels.get_filtered_by_time(
            date_from=date_from,
            date_to=date_to,
            location=location,
            title=title,
            limit=pagination.per_page,
            offset=(pagination.page - 1) * per_page,
        )

    async def get_hotel_id(self, hotel_id: int):
        return await self.db.hotels.get_one_or_none(id=hotel_id)

    async def create_hotel(self, hotel_data: HotelAdd):
        hotel = await self.db.hotels.add(hotel_data)
        await self.db.commit()
        return hotel

    async def update_hotel(self, hotel_id: int, hotel_data: HotelAdd):
        await self.db.hotels.edit(hotel_data, id=hotel_id)
        await self.db.commit()

    async def patch_hotel(self, hotel_id: int, hotel_data: HotelPATCH):
        await self.db.hotels.edit(hotel_data, exclude_unset=True, id=hotel_id)
        await self.db.commit()

    async def delete_hotel(self, hotel_id: int):
        await self.db.hotels.delete(id=hotel_id)
        await self.db.commit()

    async def get_hotel_with_check(self, hotel_id: int) -> Hotel:
        res = await self.db.hotels.get_one_or_none(id=hotel_id)
        if res is None:
            raise RoomNotFoundException
        return res
