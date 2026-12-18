import os
import secrets
import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_storepilot.db"
os.environ["JWT_SECRET"] = secrets.token_urlsafe(48)
os.environ["FRONTEND_ORIGIN"] = "http://testserver"
from app.main import app
from app.database import Base, engine

@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=engine); Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client():
    return TestClient(app)

def register(client,email="owner@example.com",business="Corner Shop"):
    return client.post("/api/auth/register",json={"full_name":"Test Owner","business_name":business,"email":email,"password":"SecurePass123!"})

def test_private_api_requires_login(client):
    assert client.get("/api/products").status_code == 401
    assert client.get("/api/dashboard").status_code == 401

def test_register_login_and_logout(client):
    response=register(client); assert response.status_code==201
    assert response.json()["user"]["business_name"]=="Corner Shop"
    assert client.get("/api/auth/me").status_code==200
    assert client.post("/api/auth/logout").status_code==200
    assert client.get("/api/products").status_code==401
    login=client.post("/api/auth/login",json={"email":"owner@example.com","password":"SecurePass123!"})
    assert login.status_code==200

def test_duplicate_email_rejected(client):
    assert register(client).status_code==201
    assert register(client).status_code==409

def test_business_data_isolation(client):
    assert register(client).status_code==201
    first=client.post("/api/products",json={"name":"Tea","sku":"T-1","category":"Grocery","price":100,"cost":70,"stock":10})
    assert first.status_code==201
    client.post("/api/auth/logout")
    assert register(client,"other@example.com","Second Store").status_code==201
    assert client.get("/api/products").json()==[]
    assert client.get("/api/dashboard").json()["product_count"]==0

def test_sale_deducts_stock_and_checks_availability(client):
    register(client)
    product=client.post("/api/products",json={"name":"Rice","sku":"R-1","price":200,"cost":150,"stock":5}).json()
    sale=client.post("/api/sales",json={"product_id":product["id"],"quantity":2})
    assert sale.status_code==201 and sale.json()["total"]==400
    assert client.get("/api/products").json()[0]["stock"]==3
    insufficient=client.post("/api/sales",json={"product_id":product["id"],"quantity":4})
    assert insufficient.status_code==400
    assert client.get("/api/products").json()[0]["stock"]==3

def test_cannot_access_another_business_product_id(client):
    register(client)
    product=client.post("/api/products",json={"name":"Milk","sku":"M-1","price":90,"stock":3}).json()
    client.post("/api/auth/logout")
    register(client,"second@example.com","Other Shop")
    response=client.delete(f"/api/products/{product['id']}")
    assert response.status_code==404


def test_session_cookie_is_http_only(client):
    response=register(client)
    cookie=response.headers.get("set-cookie", "").lower()
    assert "httponly" in cookie and "samesite=lax" in cookie

def test_rejects_untrusted_browser_origin(client):
    register(client)
    response=client.post("/api/expenses",headers={"Origin":"https://attacker.example"},json={"title":"Rent","amount":1000})
    assert response.status_code==403

def test_expenses_and_reports_are_business_scoped(client):
    register(client)
    assert client.post("/api/expenses",json={"title":"Rent","amount":1000}).status_code==201
    assert client.get("/api/reports").json()["total_expenses"]==1000
    client.post("/api/auth/logout")
    register(client,"isolated@example.com","Isolated Store")
    assert client.get("/api/expenses").json()==[]
    assert client.get("/api/reports").json()["total_expenses"]==0
