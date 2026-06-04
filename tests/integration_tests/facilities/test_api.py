async def test_get_facilities(ac):
    response = await ac.get("/facilities")
    assert response.status_code == 200
    res = response.json()
    assert isinstance(res, list)


async def test_post_facility(ac):
    facility_title = "Мини-бар"
    response = await ac.post("/facilities", json={"title": facility_title})
    assert response.status_code == 200
    res = response.json()
    assert isinstance(res, dict)
    assert "result" in res
    assert res["result"]["title"] == facility_title
