from tests.test_helpers import register_and_login


def test_create_list_and_join_community(client):
    creator_id, creator_headers = register_and_login(
        client, "amina@students.jkuat.ac.ke", "Amina Wanjiku", "JKUAT"
    )
    member_id, member_headers = register_and_login(
        client, "brian@students.uonbi.ac.ke", "Brian Otieno", "UoN"
    )

    create_res = client.post(
        "/communities/",
        json={
            "name": "Kenya Campus AI & Robotics Hub",
            "school": "JKUAT",
            "category": "Tech",
            "description": "Collaborating on AI and embedded systems projects across Kenyan universities.",
        },
        headers=creator_headers,
    )
    assert create_res.status_code == 201
    community = create_res.json()
    community_id = community["id"]
    assert community["name"] == "Kenya Campus AI & Robotics Hub"
    assert community["created_by"] == creator_id

    dup_res = client.post(
        "/communities/",
        json={
            "name": "Kenya Campus AI & Robotics Hub",
            "school": "JKUAT",
            "category": "Tech",
        },
        headers=creator_headers,
    )
    assert dup_res.status_code == 400

    list_res = client.get("/communities/", params={"school": "JKUAT"})
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    join_res = client.post(f"/communities/{community_id}/join", headers=member_headers)
    assert join_res.status_code == 201
    membership = join_res.json()
    assert membership["user_id"] == member_id
    assert membership["community_id"] == community_id
    assert membership["role"] == "member"

    dup_join = client.post(f"/communities/{community_id}/join", headers=member_headers)
    assert dup_join.status_code == 400


def test_join_nonexistent_community_returns_404(client):
    _, headers = register_and_login(client, "faith@students.ku.ac.ke", "Faith Mwangi", "KU")
    res = client.post("/communities/9999/join", headers=headers)
    assert res.status_code == 404


def test_communities_mock_mode(client, monkeypatch):
    monkeypatch.setenv("USE_MOCK_DATA", "true")
    res = client.get("/communities/")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 1
    assert data[0]["school"] == "JKUAT"

