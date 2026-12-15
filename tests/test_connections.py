from tests.test_helpers import register_and_login


def test_connection_request_and_response_flow(client):
    author_id, author_headers = register_and_login(client, "lead@students.strathmore.ac.ke", "Kevin Kamau", "Strathmore")
    applicant_id, applicant_headers = register_and_login(client, "dev@students.jkuat.ac.ke", "Mercy Njeri", "JKUAT")

    post_res = client.post(
        "/posts/",
        json={
            "post_type": "teammate_request",
            "title": "FinTech M-Pesa Analytics Dashboard",
            "content": "Looking for a backend developer experienced with FastAPI and SQL.",
            "roles_needed": "Backend Developer",
        },
        headers=author_headers,
    )
    post_id = post_res.json()["id"]

    conn_res = client.post(
        "/connections/",
        json={
            "receiver_id": author_id,
            "post_id": post_id,
            "message": "Hi Kevin, I have built two FastAPI apps and would love to join!",
        },
        headers=applicant_headers,
    )
    assert conn_res.status_code == 201
    conn = conn_res.json()
    conn_id = conn["id"]
    assert conn["status"] == "pending"

    dup_res = client.post(
        "/connections/",
        json={"receiver_id": author_id, "post_id": post_id},
        headers=applicant_headers,
    )
    assert dup_res.status_code == 400

    forbidden_respond = client.patch(
        f"/connections/{conn_id}",
        json={"status": "accepted"},
        headers=applicant_headers,
    )
    assert forbidden_respond.status_code == 403

    accept_res = client.patch(
        f"/connections/{conn_id}",
        json={"status": "accepted"},
        headers=author_headers,
    )
    assert accept_res.status_code == 200
    assert accept_res.json()["status"] == "accepted"

    list_res = client.get("/connections/", headers=author_headers)
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1
    assert list_res.json()[0]["requester_id"] == applicant_id


def test_cannot_connect_with_yourself(client):
    user_id, headers = register_and_login(client, "solo@students.kca.ac.ke", "Dennis Mutua", "KCA")
    res = client.post(
        "/connections/",
        json={"receiver_id": user_id, "message": "Self connect"},
        headers=headers,
    )
    assert res.status_code == 400

