from app.security import decode_access_token


def test_login_success(client, student):
    response = client.post(
        "/auth/login",
        json={"email": student.email, "password": "Campus2026"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert decode_access_token(body["access_token"]) == student.id


def test_login_wrong_password(client, student):
    response = client.post(
        "/auth/login",
        json={"email": student.email, "password": "WrongPass1"},
    )
    assert response.status_code == 401


def test_login_unknown_email(client):
    response = client.post(
        "/auth/login",
        json={"email": "nobody@students.uonbi.ac.ke", "password": "Campus2026"},
    )
    assert response.status_code == 401


def test_login_errors_do_not_reveal_which_part_was_wrong(client, student):
    wrong_password = client.post(
        "/auth/login",
        json={"email": student.email, "password": "WrongPass1"},
    )
    unknown_email = client.post(
        "/auth/login",
        json={"email": "nobody@students.uonbi.ac.ke", "password": "Campus2026"},
    )
    assert wrong_password.json() == unknown_email.json()


def test_login_email_is_case_insensitive(client, student):
    response = client.post(
        "/auth/login",
        json={"email": student.email.upper(), "password": "Campus2026"},
    )
    assert response.status_code == 200


def test_login_disabled_account(client, create_user):
    user = create_user(email="disabled@students.uonbi.ac.ke", is_active=False)
    response = client.post(
        "/auth/login",
        json={"email": user.email, "password": "Campus2026"},
    )
    assert response.status_code == 403


def test_form_login_for_docs_authorize_button(client, student):
    response = client.post(
        "/auth/token",
        data={"username": student.email, "password": "Campus2026"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()