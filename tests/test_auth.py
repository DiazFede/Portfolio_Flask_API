def test_register_and_login_flow(client):
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "fede@example.com",
            "password": "supersecure123",
            "full_name": "Fede Diaz",
        },
    )

    assert register_response.status_code == 201
    assert register_response.json["user"]["email"] == "fede@example.com"
    assert "access_token" in register_response.json

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "fede@example.com",
            "password": "supersecure123",
        },
    )

    assert login_response.status_code == 200
    assert login_response.json["user"]["email"] == "fede@example.com"
    assert "access_token" in login_response.json


def test_register_rejects_duplicate_emails(client):
    payload = {
        "email": "fede@example.com",
        "password": "supersecure123",
        "full_name": "Fede Diaz",
    }

    first_response = client.post("/api/auth/register", json=payload)
    second_response = client.post("/api/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
