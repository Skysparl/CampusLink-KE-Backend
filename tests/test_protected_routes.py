from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends

from app.config import settings
from app.dependencies import require_admin
from app.main import app
from app.models import User
from app.security import create_access_token


# Exists only during tests, to prove require_admin works
@app.get("/_test/admin-only")
def admin_only_route(user: User = Depends(require_admin)):
    return {"ok": True}


def test_me_with_valid_token(client, student, auth_headers):
    response = client.get("/users/me", headers=auth_headers(student))
    assert response.status_code == 200
    body = response.json()
    assert body["email"] == student.email
    assert "hashed_password" not in body


def test_me_without_token(client):
    response = client.get("/users/me")
    assert response.status_code == 401


def test_me_with_malformed_token(client):
    response = client.get("/users/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401


def test_me_with_forged_token(client, student):
    forged = jwt.encode(
        {
            "sub": str(student.id),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        "some-other-secret-that-is-long-enough-to-be-valid",
        algorithm=settings.ALGORITHM,
    )
    response = client.get("/users/me", headers={"Authorization": f"Bearer {forged}"})
    assert response.status_code == 401


def test_me_with_expired_token(client, student):
    expired = create_access_token(student.id, expires_minutes=-1)
    response = client.get("/users/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401


def test_me_when_user_was_deleted(client, db_session, student, auth_headers):
    headers = auth_headers(student)
    db_session.delete(student)
    db_session.commit()
    response = client.get("/users/me", headers=headers)
    assert response.status_code == 401


def test_me_when_user_is_disabled(client, db_session, student, auth_headers):
    headers = auth_headers(student)
    student.is_active = False
    db_session.commit()
    response = client.get("/users/me", headers=headers)
    assert response.status_code == 401


def test_admin_route_forbidden_for_student(client, student, auth_headers):
    response = client.get("/_test/admin-only", headers=auth_headers(student))
    assert response.status_code == 403


def test_admin_route_allowed_for_admin(client, admin, auth_headers):
    response = client.get("/_test/admin-only", headers=auth_headers(admin))
    assert response.status_code == 200


def test_admin_route_requires_login(client):
    response = client.get("/_test/admin-only")
    assert response.status_code == 401