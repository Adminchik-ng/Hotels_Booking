import pytest

from src.repositories.bookings import BookingsRepository
from src.repositories.users import UsersRepository
from tests.conftest import get_db_null_pull


@pytest.mark.parametrize(
    "room_id, date_from, date_to, status_code",
    [
        (1, "2026-03-05", "2026-03-07", 200),
        (1, "2026-03-05", "2026-03-07", 200),
        (1, "2026-03-05", "2026-03-07", 200),
        (1, "2026-03-05", "2026-03-07", 200),
        (1, "2026-03-05", "2026-03-07", 200),
        (1, "2026-03-05", "2026-03-07", 500),
    ],
)
async def test_add_booking(authenticated_ac, room_id, date_from, date_to, status_code):
    # user_id = (await db.users.get_all())[0].id
    response = await authenticated_ac.post(
        "/bookings",
        json={
            "room_id": room_id,
            "date_from": date_from,
            "date_to": date_to,
        },
    )
    if response.status_code == 200:
        res = response.json()
        assert isinstance(res, dict)
        assert res["status"] == "ok"
        assert "result" in res


@pytest.fixture(scope="module")
async def delete_booking():
    async for database in get_db_null_pull():
        await BookingsRepository(database).delete()
        await database.commit()


@pytest.mark.parametrize(
    "room_id, date_from, date_to, status_code, booking_count",
    [
        (1, "2026-03-05", "2026-03-07", 200, 1),
        (1, "2026-03-05", "2026-03-07", 200, 2),
        (1, "2026-03-05", "2026-03-07", 200, 3),
    ],
)
async def test_add_and_get_bookings(
    db,
    delete_booking,
    authenticated_ac,
    room_id,
    date_from,
    date_to,
    status_code,
    booking_count,
):
    user_id = (await UsersRepository(db).get_all())[0].id

    response = await authenticated_ac.post(
        "/bookings",
        json={
            "room_id": room_id,
            "date_from": date_from,
            "date_to": date_to,
        },
    )

    assert response.status_code == 200

    user_bookings_resp = await authenticated_ac.get(
        "/bookings/me",
        params={
            "user_id": user_id,
        },
    )

    # print(f"{user_bookings_resp.json()=}")
    assert user_bookings_resp.status_code == 200
    assert len(user_bookings_resp.json()) == booking_count
