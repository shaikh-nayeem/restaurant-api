def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_home_page_is_website(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Nayeem's Kitchen" in response.text


def test_signup_returns_user_without_password(client):
    response = client.post("/auth/signup", json={"email": "a@test.com", "full_name": "A", "password": "password123"})
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "a@test.com"
    assert body["role"] == "customer"
    assert "password" not in body and "password_hash" not in body


def test_signup_duplicate_email(client):
    data = {"email": "a@test.com", "full_name": "A", "password": "password123"}
    client.post("/auth/signup", json=data)
    assert client.post("/auth/signup", json=data).status_code == 409


def test_signup_short_password(client):
    response = client.post("/auth/signup", json={"email": "a@test.com", "full_name": "A", "password": "short"})
    assert response.status_code == 422


def test_signup_cannot_set_admin_role(client):
    data = {"email": "a@test.com", "full_name": "A", "password": "password123", "role": "admin"}
    assert client.post("/auth/signup", json=data).json()["role"] == "customer"


def test_email_is_case_insensitive(client):
    client.post("/auth/signup", json={"email": "Mixed@Test.com", "full_name": "A", "password": "password123"})
    response = client.post("/auth/login", data={"username": "mixed@test.com", "password": "password123"})
    assert response.status_code == 200


def test_login_wrong_password(client):
    client.post("/auth/signup", json={"email": "a@test.com", "full_name": "A", "password": "password123"})
    response = client.post("/auth/login", data={"username": "a@test.com", "password": "wrong-password"})
    assert response.status_code == 401


def test_me_with_token(client, customer_headers):
    response = client.get("/auth/me", headers=customer_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "customer@test.com"


def test_me_without_token(client):
    assert client.get("/auth/me").status_code == 401


def test_me_with_fake_token(client):
    assert client.get("/auth/me", headers={"Authorization": "Bearer fake"}).status_code == 401


def test_list_users_admin_only(client, customer_headers, admin_headers):
    assert client.get("/users", headers=customer_headers).status_code == 403
    assert client.get("/users", headers=admin_headers).status_code == 200
