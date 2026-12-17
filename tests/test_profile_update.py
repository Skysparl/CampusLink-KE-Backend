def test_student_updates_own_profile(client, student, auth_headers):
    res = client.patch(
        "/users/me",
        headers=auth_headers(student),
        json={"course": "BSc IT", "field_of_study": "Other", "year_of_study": 3, "skills": "React,SQL"},
    )
    assert res.status_code == 200
    assert res.json()["year_of_study"] == 3
    assert client.get("/users/me", headers=auth_headers(student)).json()["skills"] == "React,SQL"


def test_update_cannot_change_role_or_email(client, student, auth_headers):
    res = client.patch(
        "/users/me",
        headers=auth_headers(student),
        json={"role": "admin", "email": "other@example.com"},
    )
    assert res.json()["role"] == "student"
    assert res.json()["email"] == student.email


def test_update_requires_login(client):
    assert client.patch("/users/me", json={"course": "x"}).status_code == 401
