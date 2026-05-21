from datetime import date

from src.exception import (
    check_date_from_is_after_than_date_to,
    RoomNotFoundException,
    RoomNotFoundHTTPException,
)
from src.schemas.facilities import RoomFacilitiesAdd
from src.schemas.rooms import (
    RoomRequest,
    RoomAdd,
    RoomPatchRequest,
    RoomPatch,
    RoomWithRels,
)
from src.services.base import BaseService
from src.services.hotels import HotelService


class RoomService(BaseService):
    async def get_rooms(
        self,
        hotel_id: int,
        date_from: date,
        date_to: date,
    ):
        check_date_from_is_after_than_date_to(date_from=date_from, date_to=date_to)

        return await self.db.rooms.get_filtered_by_time(
            hotel_id=hotel_id, date_from=date_from, date_to=date_to
        )

    async def get_room_id(self, hotel_id: int, room_id: int):
        try:
            return await self.db.rooms.get_one_with_rels(id=room_id, hotel_id=hotel_id)
        except RoomNotFoundException:
            raise RoomNotFoundHTTPException

    async def create_room(self, hotel_id: int, room_data: RoomRequest):
        await HotelService(self.db).get_hotel_with_check(hotel_id=hotel_id)

        _room_data = RoomAdd(**room_data.model_dump(), hotel_id=hotel_id)
        room = await self.db.rooms.add(_room_data)

        rooms_facilities_data = [
            RoomFacilitiesAdd(room_id=room.id, facility_id=f_id)
            for f_id in room_data.facilities_ids
        ]
        await self.db.rooms_facilities.add_bulk(rooms_facilities_data)
        await self.db.commit()

    async def delete_room(self, hotel_id: int, room_id: int):
        await HotelService(self.db).get_hotel_with_check(hotel_id=hotel_id)
        await self.get_room_with_check(room_id=room_id)

        await self.db.rooms.delete(id=room_id, hotel_id=hotel_id)
        await self.db.commit()

    async def update_room(self, hotel_id: int, room_id: int, room_data: RoomRequest):
        await HotelService(self.db).get_hotel_with_check(hotel_id=hotel_id)
        await self.get_room_with_check(room_id=room_id)

        await self.db.rooms_facilities.set_room_facilities(
            room_id, room_data.facilities_ids
        )
        room_data = RoomAdd(**room_data.model_dump(), hotel_id=hotel_id)
        await self.db.rooms.edit(room_data, id=room_id)
        await self.db.commit()

    async def patch_hotel(
        self, hotel_id: int, room_id: int, room_data: RoomPatchRequest
    ):
        await HotelService(self.db).get_hotel_with_check(hotel_id=hotel_id)
        await self.get_room_with_check(room_id=room_id)

        _room_data_dict = room_data.model_dump(exclude_unset=True)
        if "facilities_ids" in _room_data_dict:
            await self.db.rooms_facilities.set_room_facilities(
                room_id, _room_data_dict["facilities_ids"]
            )
        room_data = RoomPatch(**_room_data_dict)
        await self.db.rooms.edit(
            room_data, exclude_unset=True, hotel_id=hotel_id, id=room_id
        )
        await self.db.commit()

    async def get_room_with_check(self, room_id: int) -> RoomWithRels:
        res = await self.db.rooms.get_one_or_none(id=room_id)
        if res is None:
            raise RoomNotFoundException
        return res
