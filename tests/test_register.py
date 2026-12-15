import pytest

from app.models import User

VALID_REGISTRATION = {
    "email": "wanjiku@students.uonbi.ac.ke",
    "password": "Campus2026",
    "full_name": "Wanjiku Kamau",
    "school": "University of Nairobi",
    "course": "Computer Science",
    "year_of_study": 2,
}


def test_register_success(client):
    response = client.post("/auth/register", json=VALID_REGISTRATION)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "wanjiku@students.uonbi.ac.ke"
    assert body["full_name"] == "Wanjiku Kamau"
    assert body["role"] == "student"
    assert body["is_active"] is True
    assert "id" in body
    assert "password" not in body
    assert "hashed_password" not in body


def test_register_lowercases_email(client):
    data = {**VALID_REGISTRATION, "email": "Wanjiku@Students.UONBI.ac.ke"}
    response = client.post("/auth/register", json=data)
    assert response.status_code == 201
    assert response.json()["email"] == "wanjiku@students.uonbi.ac.ke"


def test_register_duplicate_email(client):
    client.post("/auth/register", json=VALID_REGISTRATION)
    response = client.post("/auth/register", json=VALID_REGISTRATION)
    assert response.status_code == 409


def test_register_duplicate_email_different_case(client):
    client.post("/auth/register", json=VALID_REGISTRATION)
    data = {**VALID_REGISTRATION, "email": "WANJIKU@students.uonbi.ac.ke"}
    response = client.post("/auth/register", json=data)
    assert response.status_code == 409


def test_register_invalid_email(client):
    data = {**VALID_REGISTRATION, "email": "not-an-email"}
    response = client.post("/auth/register", json=data)
    assert response.status_code == 422


@pytest.mark.parametrize("bad_password", ["short1", "onlyletters", "12345678"])
def test_register_weak_password(client, bad_password):
    data = {**VALID_REGISTRATION, "password": bad_password}
    response = client.post("/auth/register", json=data)
    assert response.status_code == 422


def test_register_password_too_long(client):
    data = {**VALID_REGISTRATION, "password": "a1" * 40}
    response = client.post("/auth/register", json=data)
    assert response.status_code == 422


def test_register_missing_required_field(client):
    data = {k: v for k, v in VALID_REGISTRATION.items() if k != "full_name"}
    response = client.post("/auth/register", json=data)
    assert response.status_code == 422


def test_password_is_stored_hashed(client, db_session):
    client.post("/auth/register", json=VALID_REGISTRATION)
    user = db_session.query(User).filter_by(email="wanjiku@students.uonbi.ac.ke").one()
    assert user.hashed_password != VALID_REGISTRATION["password"]
    assert user.hashed_password.startswith("$2")