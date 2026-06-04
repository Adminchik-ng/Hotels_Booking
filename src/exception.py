from datetime import date

from fastapi import HTTPException


class MyAppException(Exception):
    detail = "Стандартная ошибка приложения"

    def __init__(self, *args, **kwargs):
        super().__init__(self.detail, *args, **kwargs)


class ObjectNotFoundException(MyAppException):
    detail = "Объект не найден"


class UserAlreadyExistsException(MyAppException):
    detail = "Пользователь уже существует"


class IncorrectPasswordException(MyAppException):
    detail = "Неправильный пароль"


class UserNotFoundException(MyAppException):
    detail = "Пользователь не найден"


class RoomNotFoundException(MyAppException):
    detail = "Номер не найден"


class HotelNotFoundException(MyAppException):
    detail = "Отель не найден"


class AllRoomsAreBookedException(MyAppException):
    detail = "Не осталось свободных номеров"


class ObjectAlreadyExistsException(MyAppException):
    detail = "Объект уже существует"


class ExpiredJWTTokenException(MyAppException):
    detail = "Срок действия токена истек"


class InvalidTokenException(MyAppException):
    detail = "Неправильный токен"

def check_date_from_is_after_than_date_to(date_from: date, date_to: date) -> None:
    if date_from >= date_to:
        raise HTTPException(
            status_code=422, detail="Дата заезда не может быть позже дата выезда"
        )


class MyAppHTTPException(HTTPException):
    status_code = 500
    detail = None

    def __init__(self):
        super().__init__(status_code=self.status_code, detail=self.detail)


class HotelNotFoundHTTPException(MyAppHTTPException):
    status_code = 404
    detail = "Отель не найден"


class AllRoomsAreBookedHTTPException(MyAppHTTPException):
    status_code = 404
    detail = "Не осталось свободных номеров"


class UserNotFoundHTTPException(MyAppHTTPException):
    status_code = 404
    detail = "Пользователь не найден"


class IncorrectPasswordHTTPException(MyAppHTTPException):
    status_code = 422
    detail = "Неправильный пароль"


class UserAlreadyExistsHTTPException(MyAppHTTPException):
    status_code = 422
    detail = "Пользователь уже существует"


class RoomNotFoundHTTPException(MyAppHTTPException):
    status_code = 404
    detail = "Номер не найден"


class ExpiredJWTTokenHTTPException(MyAppHTTPException):
    status_code = 403
    detail = "Срок действия токена истек"

class InvalidTokenHTTPException(MyAppHTTPException):
    status_code = 403
    detail = "Неправильный токен"
