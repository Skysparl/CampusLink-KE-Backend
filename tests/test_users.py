def make_user_and_headers(client, email, full_name, **extra):
    # Adapt this to match your existing test_helpers / conftest.
    payload = {
        "email": email,
        "password": "Campus2026",
        "full_name": full_name,
        **extra,
    }
    client.post("/auth/register", json=payload)
    res = client.post(
        "/auth/login", json={"email": email, "password": "Campus2026"}
    )
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


CARD_FIELDS = {
    "id",
    "full_name",
    "school",
    "course", "field_of_study",
    "year_of_study",
    "skills",
    "looking_for",
}


def test_list_requires_token(client):
    res = client.get("/users")
    assert res.status_code == 401


def test_list_excludes_current_user(client):
    headers = make_user_and_headers(client, "a@uni.ac.ke", "Alice Wanjiku")
    make_user_and_headers(client, "b@uni.ac.ke", "Brian Otieno")

    res = client.get("/users", headers=headers)
    assert res.status_code == 200
    names = [u["full_name"] for u in res.json()["items"]]
    assert "Brian Otieno" in names
    assert "Alice Wanjiku" not in names


def test_list_returns_only_card_fields(client):
    headers = make_user_and_headers(client, "a@uni.ac.ke", "Alice Wanjiku")
    make_user_and_headers(client, "b@uni.ac.ke", "Brian Otieno")

    items = client.get("/users", headers=headers).json()["items"]
    assert items
    for u in items:
        assert set(u.keys()) == CARD_FIELDS


def test_search_by_name(client):
    headers = make_user_and_headers(client, "a@uni.ac.ke", "Alice Wanjiku")
    make_user_and_headers(client, "b@uni.ac.ke", "Brian Otieno")
    make_user_and_headers(client, "c@uni.ac.ke", "Carol Achieng")

    res = client.get("/users", params={"search": "brian"}, headers=headers)
    data = res.json()
    names = [u["full_name"] for u in data["items"]]
    assert names == ["Brian Otieno"]
    assert data["total"] == 1


def test_filter_by_school(client):
    headers = make_user_and_headers(client, "a@uni.ac.ke", "Alice Wanjiku")
    make_user_and_headers(
        client, "b@uni.ac.ke", "Brian Otieno", school="University of Nairobi"
    )
    make_user_and_headers(client, "c@uni.ac.ke", "Carol Achieng", school="Moi University")

    res = client.get("/users", params={"school": "nairobi"}, headers=headers)
    names = [u["full_name"] for u in res.json()["items"]]
    assert names == ["Brian Otieno"]


def test_filter_by_year_of_study(client):
    headers = make_user_and_headers(client, "a@uni.ac.ke", "Alice Wanjiku")
    make_user_and_headers(client, "b@uni.ac.ke", "Brian Otieno", year_of_study=2)
    make_user_and_headers(client, "c@uni.ac.ke", "Carol Achieng", year_of_study=3)

    res = client.get("/users", params={"year_of_study": 3}, headers=headers)
    names = [u["full_name"] for u in res.json()["items"]]
    assert names == ["Carol Achieng"]


def test_pagination_details(client):
    headers = make_user_and_headers(client, "a@uni.ac.ke", "Alice Wanjiku")
    for i in range(4):
        make_user_and_headers(client, f"s{i}@uni.ac.ke", f"Student {i}")

    res = client.get("/users", params={"limit": 2, "offset": 0}, headers=headers)
    data = res.json()
    assert len(data["items"]) == 2
    assert data["total"] == 4
    assert data["limit"] == 2
    assert data["offset"] == 0
    assert data["page"] == 1
    assert data["total_pages"] == 2
    assert data["has_next"] is True
    assert data["has_previous"] is False

    res2 = client.get("/users", params={"limit": 2, "offset": 2}, headers=headers)
    data2 = res2.json()
    assert len(data2["items"]) == 2
    assert data2["page"] == 2