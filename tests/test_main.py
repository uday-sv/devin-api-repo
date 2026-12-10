import pytest
from fastapi.testclient import TestClient

from main import app, employees


@pytest.fixture(autouse=True)
def reset_store():
    employees.clear()
    yield
    employees.clear()


client = TestClient(app)

VALID_EMPLOYEE = {
    "name": "Alice Smith",
    "email": "alice@example.com",
    "department": "Engineering",
    "salary": 95000.0,
}


def create_employee(**overrides):
    payload = {**VALID_EMPLOYEE, **overrides}
    return client.post("/employees", json=payload)


def test_create_employee():
    response = create_employee()
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["name"] == VALID_EMPLOYEE["name"]
    assert body["email"] == VALID_EMPLOYEE["email"]
    assert body["department"] == VALID_EMPLOYEE["department"]
    assert body["salary"] == VALID_EMPLOYEE["salary"]


def test_create_employee_invalid_email():
    response = create_employee(email="not-an-email")
    assert response.status_code == 422


def test_create_employee_negative_salary():
    response = create_employee(salary=-1)
    assert response.status_code == 422


def test_create_employee_missing_field():
    response = client.post("/employees", json={"name": "Bob"})
    assert response.status_code == 422


def test_list_employees():
    create_employee()
    create_employee(name="Bob Jones", email="bob@example.com")
    response = client.get("/employees")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_employee():
    created = create_employee().json()
    response = client.get(f"/employees/{created['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == VALID_EMPLOYEE["name"]


def test_get_employee_not_found():
    response = client.get("/employees/999")
    assert response.status_code == 404


def test_update_employee():
    created = create_employee().json()
    response = client.put(
        f"/employees/{created['id']}",
        json={"salary": 110000.0, "department": "Product"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["salary"] == 110000.0
    assert body["department"] == "Product"
    assert body["name"] == VALID_EMPLOYEE["name"]


def test_update_employee_not_found():
    response = client.put("/employees/999", json={"salary": 1})
    assert response.status_code == 404


def test_update_employee_invalid():
    created = create_employee().json()
    response = client.put(f"/employees/{created['id']}", json={"salary": -5})
    assert response.status_code == 422


def test_delete_employee():
    created = create_employee().json()
    response = client.delete(f"/employees/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/employees/{created['id']}").status_code == 404


def test_delete_employee_not_found():
    response = client.delete("/employees/999")
    assert response.status_code == 404


def test_openapi_docs_available():
    assert client.get("/openapi.json").status_code == 200
    assert client.get("/docs").status_code == 200
