def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200

def test_register_user(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "tester@example.com", "password": "securepassword"}
    )
    assert response.status_code == 200
    assert response.json()["email"] == "tester@example.com"

def test_login_user(client):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "tester@example.com", "password": "securepassword"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
