# ruff: disable[E402]
import json
from unittest import mock

mock.patch("fastapi_cache.decorator.cache", lambda *args, **kwargs: lambda f: f).start()

import pytest

from src.api.dependencies import get_db
from src.config import settings
from src.database import Base, engine_null_pool, async_session_maker_null_pool
from httpx import ASGITransport, AsyncClient

from main import app
from src.schemas.hotels import HotelAdd
from src.schemas.rooms import RoomAdd
from src.utils.db_manager import DBManager


@pytest.fixture(autouse=True, scope="session")
async def check_test_mode():
    assert settings.MODE == "TEST"


async def get_db_null_pull():
    async with DBManager(session_factory=async_session_maker_null_pool) as db:
        yield db


@pytest.fixture(scope="function")
async def db() -> DBManager:
    async for db in get_db_null_pull():
        yield db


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
    async with DBManager(session_factory=async_session_maker_null_pool) as db_:
        hotels = [HotelAdd.model_validate(hotel) for hotel in mock_hotels]
        await db_.hotels.add_bulk(hotels)

        rooms = [RoomAdd.model_validate(room) for room in mock_rooms]
        await db_.rooms.add_bulk(rooms)

        await db_.commit()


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
