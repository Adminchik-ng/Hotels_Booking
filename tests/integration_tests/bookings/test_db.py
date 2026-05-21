from datetime import date

from src.schemas.bookings import BookingAdd, BookingPATCH


async def test_booking_crud(db):
    user_id = (await db.users.get_all())[0].id
    room_id = (await db.users.get_all())[0].id
    booking_data = BookingAdd(
        user_id=user_id,
        room_id=room_id,
        date_from=date(year=2025, month=12, day=12),
        date_to=date(year=2026, month=1, day=1),
        price=100,
    )
    await db.bookings.add(booking_data)

    booking_from_db = await db.bookings.get_one_or_none(**booking_data.model_dump())
    assert booking_from_db
    assert booking_from_db.user_id == user_id
    assert booking_from_db.room_id == room_id

    booking_id = booking_from_db.id

    edited_booking_data = BookingPATCH(
        date_from=date(year=2025, month=12, day=15),
        date_to=date(year=2026, month=1, day=12),
        price=10000,
    )

    edited_booking_from_db = await db.bookings.edit(
        edited_booking_data, exclude_unset=True, id=booking_id
    )
    assert edited_booking_from_db
    assert edited_booking_from_db.date_from == edited_booking_data.date_from
    assert edited_booking_from_db.date_to == edited_booking_data.date_to
    assert edited_booking_from_db.price == edited_booking_data.price

    await db.bookings.delete(id=booking_id)

    await db.commit()
