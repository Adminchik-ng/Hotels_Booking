from fastapi import FastAPI, Request
from src.exception import (
    UserNotFoundHTTPException,
    UserNotFoundException,
    RoomNotFoundException,
    UserAlreadyExistsException,
    IncorrectPasswordException,
    IncorrectPasswordHTTPException,
    UserAlreadyExistsHTTPException,
    RoomNotFoundHTTPException, AllRoomsAreBookedHTTPException, AllRoomsAreBookedException, HotelNotFoundHTTPException,
    HotelNotFoundException, ExpiredJWTTokenException, ExpiredJWTTokenHTTPException, InvalidTokenHTTPException,
    InvalidTokenException,
)


def register_exception_handlers(app: FastAPI):
    @app.exception_handler(UserNotFoundException)
    async def user_not_found_exception_handler(request: Request, exc: UserNotFoundException):
        raise UserNotFoundHTTPException

    @app.exception_handler(IncorrectPasswordException)
    async def incorrect_password_exception_handler(request: Request, exc: IncorrectPasswordException):
        raise IncorrectPasswordHTTPException

    @app.exception_handler(UserAlreadyExistsException)
    async def user_already_exists_exception_handler(request: Request, exc: UserAlreadyExistsException):
        raise UserAlreadyExistsHTTPException

    @app.exception_handler(RoomNotFoundException)
    async def _exception_handler(request: Request, exc: RoomNotFoundException):
        raise RoomNotFoundHTTPException

    @app.exception_handler(AllRoomsAreBookedException)
    async def _exception_handler(request: Request, exc: AllRoomsAreBookedException):
        raise AllRoomsAreBookedHTTPException

    @app.exception_handler(HotelNotFoundException)
    async def _exception_handler(request: Request, exc: HotelNotFoundException):
        raise HotelNotFoundHTTPException

    @app.exception_handler(ExpiredJWTTokenException)
    async def _exception_handler(request: Request, exc: ExpiredJWTTokenException):
        raise ExpiredJWTTokenHTTPException

    @app.exception_handler(InvalidTokenException)
    async def _exception_handler(request: Request, exc: InvalidTokenException):
        raise InvalidTokenHTTPException

    # @app.exception_handler()
    # async def _exception_handler(request: Request, exc: ):
    #     raise

    # @app.exception_handler()
    # async def _exception_handler(request: Request, exc: ):
    #     raise

    # @app.exception_handler()
    # async def _exception_handler(request: Request, exc: ):
    #     raise

    # @app.exception_handler()
    # async def _exception_handler(request: Request, exc: ):
    #     raise
