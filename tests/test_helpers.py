def register_and_login(client, email: str, full_name: str, school: str = "JKUAT") -> tuple[int, dict]:
    reg_res = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "StrongPassword123",
            "full_name": full_name,
            "school": school,
            "course": "Computer Science",
            "year_of_study": 3,
            "skills": "Python, React",
        },
    )
    assert reg_res.status_code == 201
    user_id = reg_res.json()["id"]

    login_res = client.post(
        "/auth/token",
        data={"username": email, "password": "StrongPassword123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    return user_id, {"Authorization": f"Bearer {token}"}

