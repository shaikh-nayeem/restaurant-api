import os

os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://restaurant:restaurant_dev@localhost:5433/restaurant_test",
)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.database import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base, User  # noqa: E402

PASSWORD = "password123"


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture(autouse=True)
def clean_tables():
    yield
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE order_items, orders, menu_items, users RESTART IDENTITY CASCADE"))


@pytest.fixture
def client():
    return TestClient(app)


def signup_and_login(client, email, role="customer"):
    client.post("/auth/signup", json={"email": email, "full_name": "Test User", "password": PASSWORD})
    if role == "admin":
        with SessionLocal() as db:
            db.query(User).filter(User.email == email).update({"role": "admin"})
            db.commit()
    token = client.post("/auth/login", data={"username": email, "password": PASSWORD}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def customer_headers(client):
    return signup_and_login(client, "customer@test.com")


@pytest.fixture
def admin_headers(client):
    return signup_and_login(client, "admin@test.com", role="admin")


@pytest.fixture
def menu_item(client, admin_headers):
    data = {"name": "Nasi Lemak", "price": "8.50", "category": "main"}
    return client.post("/menu", json=data, headers=admin_headers).json()
