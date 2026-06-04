# ruff: disable[E402]
import json
from unittest import mock

import pytest
from httpx import ASGITransport, AsyncClient

from src.repositories.hotels import HotelsRepository
from src.repositories.rooms import RoomsRepository

mock.patch("fastapi_cache.decorator.cache", lambda *args, **kwargs: lambda f: f).start()

from src.api.dependencies import get_db # Noqa E402
from src.config import settings # Noqa E402
from src.database import Base, engine_null_pool, async_session_maker_null_pool # Noqa E402
from main import app # Noqa E402
from src.schemas.hotels import HotelAdd # Noqa E402
from src.schemas.rooms import RoomAdd # Noqa E402



@pytest.fixture(autouse=True, scope="session")
async def check_test_mode():
    assert settings.MODE == "TEST"


async def get_db_null_pull():
    db = async_session_maker_null_pool()
    try:
        yield db
        await db.commit()
    except Exception:
        await db.rollback()
        raise
    finally:
        await db.close()


@pytest.fixture(scope="function")
async def db():
    async for session in get_db_null_pull():
        yield session


app.dependency_overrides[get_db] = get_db_null_pull


@pytest.fixture(autouse=True, scope="session")
async def setup_database(check_test_mode):
    async with engine_null_pool.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    with open("tests/mock_hotels.json", "r", encoding="utf-8") as f:
        mock_hotels = json.load(f)
    with open("tests/mock_rooms.json", "r", encoding="utf-8") as f:
        mock_rooms = json.load(f)
    hotels = [HotelAdd.model_validate(hotel) for hotel in mock_hotels]
    rooms = [RoomAdd.model_validate(room) for room in mock_rooms]
    db_ = async_session_maker_null_pool()  # Создаём сессию
    try:
        await HotelsRepository(db_).add_bulk(hotels)
        await RoomsRepository(db_).add_bulk(rooms)
        await db_.commit()
    except Exception:
        await db_.rollback()
        raise
    finally:
        await db_.close()


@pytest.fixture(scope="session")
async def ac() -> AsyncClient:
    async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac


@pytest.fixture(autouse=True, scope="session")
async def register_user(setup_database, ac):
    await ac.post(
        "/auth/register",
        json={
            "email": "mylucky@mail.ru",
            "password": "1264987",
            "first_name": "John",
            "last_name": "Doe",
        },
    )


@pytest.fixture(scope="session")
async def authenticated_ac(ac, register_user):
    await ac.post(
        "/auth/login",
        json={
            "email": "mylucky@mail.ru",
            "password": "1264987",
        },
    )
    assert ac.cookies["access_token"]
    yield ac
