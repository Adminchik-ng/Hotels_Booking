from src.services.auth import AuthService
from src.repositories.users import UsersRepository


def test_create_access_token(db):
    users_rep = UsersRepository(db)
    data = {"user_id": 1}
    jwt_token = AuthService(users_rep).create_access_token(data)

    assert jwt_token
    assert isinstance(jwt_token, str)
