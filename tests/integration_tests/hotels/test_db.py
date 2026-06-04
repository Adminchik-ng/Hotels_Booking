from src.repositories.hotels import HotelsRepository
from src.schemas.hotels import HotelAdd


async def test_add_hotel(db):
    hotel_data = HotelAdd(title="Название отеля", location="Размещение отеля")
    await HotelsRepository(db).add(hotel_data)
    await db.commit()
