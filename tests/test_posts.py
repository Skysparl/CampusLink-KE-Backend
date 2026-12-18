from tests.test_helpers import register_and_login


def test_create_list_update_and_delete_post(client):
    _, headers = register_and_login(client, "amina@students.jkuat.ac.ke", "Amina Wanjiku")

    create_res = client.post(
        "/posts/",
        json={
            "post_type": "teammate_request",
            "title": "Nairobi Campus Shuttle Tracker",
            "content": "Building a real-time matatu and campus shuttle tracker for students.",
            "roles_needed": "React Developer, UI/UX Designer",
        },
        headers=headers,
    )
    assert create_res.status_code == 201
    post = create_res.json()
    post_id = post["id"]
    assert post["title"] == "Nairobi Campus Shuttle Tracker"
    assert post["status"] == "open"

    list_res = client.get("/posts/", params={"post_type": "teammate_request"})
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    patch_res = client.patch(
        f"/posts/{post_id}",
        json={"status": "closed"},
        headers=headers,
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "closed"

    delete_res = client.delete(f"/posts/{post_id}", headers=headers)
    assert delete_res.status_code == 204

    get_res = client.get(f"/posts/{post_id}")
    assert get_res.status_code == 404


def test_cannot_edit_or_delete_another_students_post(client):
    _, owner_headers = register_and_login(client, "owner@students.uonbi.ac.ke", "Brian Otieno", "UoN")
    _, other_headers = register_and_login(client, "other@students.ku.ac.ke", "Faith Mwangi", "KU")

    create_res = client.post(
        "/posts/",
        json={
            "post_type": "idea",
            "title": "Peer Note Sharing Platform",
            "content": "A centralized hub for past papers and verified lecture notes.",
        },
        headers=owner_headers,
    )
    post_id = create_res.json()["id"]

    edit_res = client.patch(f"/posts/{post_id}", json={"title": "Hacked Title"}, headers=other_headers)
    assert edit_res.status_code == 403

    del_res = client.delete(f"/posts/{post_id}", headers=other_headers)
    assert del_res.status_code == 403


def test_posts_mock_mode(client, monkeypatch):
    monkeypatch.setenv("USE_MOCK_DATA", "true")
    res = client.get("/posts/")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 1
    assert "JKUAT AgriTech" in data[0]["title"]



def test_posts_include_author_name_and_school(client, student, auth_headers):
    created = client.post(
        "/posts/",
        headers=auth_headers(student),
        json={"post_type": "idea", "title": "Campus app", "content": "A long enough description"},
    )
    assert created.json()["author_name"] == student.full_name

    listed = client.get("/posts/").json()
    assert listed[0]["author_name"] == student.full_name
    assert "author_school" in listed[0]
