import pytest


@pytest.mark.parametrize(
    "email, first_name, last_name, password, status_code",
    [
        ("ivan@mail.com", "Ivan", "Ivanov", "12365fds48", 200),
        ("Vasek335@mail.com", "Vasily", "Petrov", "6456s4df", 200),
        ("john@mail.com", "John", "Black", "jknbvdsa51515", 200),
        ("Ne_email", "John", "Black", "jknbvdsa51515", 422),
        ("john@mail", "John", "Black", "jknbvdsdfa51515", 422),
    ],
)
async def test_auth_flow(
    ac, email: str, first_name: str, last_name: str, password: str, status_code: int
):
    # register
    register_response = await ac.post(
        "/auth/register",
        json={
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "password": password,
        },
    )
    assert register_response.status_code == status_code
    if status_code != 200:
        return

    # login
    login_response = await ac.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )
    assert login_response.status_code == 200
    assert "access_token" in login_response.cookies
    login_res = login_response.json()
    assert "access_token" in login_res
    assert login_res["access_token"]

    # me
    me_response = await ac.get("/auth/me")
    assert me_response.status_code == 200
    me_res = me_response.json()
    assert me_res["email"] == email
    assert me_res["first_name"] == first_name
    assert me_res["last_name"] == last_name
    assert "password" not in login_res
    assert "hashed_password" not in login_res

    # logout
    logout_response = await ac.delete(
        "/auth/logout",
    )
    assert logout_response.status_code == 200
    print(logout_response.cookies)
    assert "access_token" not in logout_response.cookies
