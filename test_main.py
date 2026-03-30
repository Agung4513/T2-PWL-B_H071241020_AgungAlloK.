import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app, get_db
from database import Base
import models

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_auth_workflow():
    reg_res = client.post("/register", json={"username": "mamat", "password": "123", "role": "user"})
    assert reg_res.status_code == 200
    
    login_res = client.post("/token", data={"username": "mamat", "password": "123"})
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()

def test_create_and_read_items():
    client.post("/register", json={"username": "admin_oke", "password": "123", "role": "admin"})
    login = client.post("/token", data={"username": "admin_oke", "password": "123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    res_post = client.post("/items/", headers=headers, json={"title": "Buku PWL", "description": "Belajar FastAPI"})
    assert res_post.status_code == 200
    assert res_post.json()["title"] == "Buku PWL"

    res_get = client.get("/items/", headers=headers)
    assert res_get.status_code == 200
    assert len(res_get.json()) > 0

def test_rbac_access_denied():
    client.post("/register", json={"username": "user_biasa", "password": "123", "role": "user"})
    login = client.post("/token", data={"username": "user_biasa", "password": "123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    res = client.post("/items/", headers=headers, json={"title": "Ilegal", "description": "Gagal"})
    
    assert res.status_code == 403
    assert res.json()["detail"] == "Akses ditolak: Anda bukan Admin"