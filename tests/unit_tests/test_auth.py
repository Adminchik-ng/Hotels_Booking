from src.repositories.users import UsersRepository
from src.services.auth import AuthService


def test_create_and_decode_access_token(db):
    users_rep = UsersRepository(db)

    data = {"user_id": 1}
    jwt_token = AuthService(users_rep).create_access_token(data)

    assert jwt_token
    assert isinstance(jwt_token, str)

    payload = AuthService(users_rep).decode_token(jwt_token)
    assert payload
    assert payload["user_id"] == data["user_id"]
