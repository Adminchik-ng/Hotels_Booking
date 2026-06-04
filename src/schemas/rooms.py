from pydantic import BaseModel

from src.schemas.facilities import Facilities


class RoomRequest(BaseModel):
    title: str
    description: str | None
    price: int
    quantity: int
    facilities_ids: list[int] = []


class RoomAdd(BaseModel):
    title: str
    description: str | None
    price: int
    quantity: int
    hotel_id: int


class Room(RoomAdd):
    id: int


class RoomWithRels(Room):
    facilities: list[Facilities]


class RoomPatch(BaseModel):
    title: str | None = None
    description: str | None = None
    price: int | None = None
    quantity: int | None = None


class RoomPatchRequest(RoomPatch):
    facilities_ids: list[int] = []
