import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_store():
    from app import main

    main.employees.clear()
    main._next_id = 1
    yield


def sample_employee(**overrides):
    data = {
        "name": "Ada Lovelace",
        "email": "ada@example.com",
        "department": "Engineering",
        "role": "Software Engineer",
        "salary": 75000.0,
    }
    data.update(overrides)
    return data


def test_create_employee():
    response = client.post("/employees", json=sample_employee())
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["name"] == "Ada Lovelace"
    assert body["email"] == "ada@example.com"


def test_create_employee_invalid_email():
    response = client.post("/employees", json=sample_employee(email="not-an-email"))
    assert response.status_code == 422


def test_create_employee_invalid_salary():
    response = client.post("/employees", json=sample_employee(salary=-100))
    assert response.status_code == 422


def test_create_employee_missing_field():
    payload = sample_employee()
    del payload["name"]
    response = client.post("/employees", json=payload)
    assert response.status_code == 422


def test_list_employees():
    client.post("/employees", json=sample_employee())
    client.post(
        "/employees",
        json=sample_employee(name="Grace Hopper", email="grace@example.com", department="HR"),
    )
    response = client.get("/employees")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_list_employees_filter_by_department():
    client.post("/employees", json=sample_employee())
    client.post(
        "/employees",
        json=sample_employee(name="Grace Hopper", email="grace@example.com", department="HR"),
    )
    response = client.get("/employees", params={"department": "engineering"})
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["department"] == "Engineering"


def test_get_employee():
    created = client.post("/employees", json=sample_employee()).json()
    response = client.get(f"/employees/{created['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == "Ada Lovelace"


def test_get_employee_not_found():
    response = client.get("/employees/999")
    assert response.status_code == 404


def test_replace_employee():
    created = client.post("/employees", json=sample_employee()).json()
    response = client.put(
        f"/employees/{created['id']}",
        json=sample_employee(name="Ada Byron", department="Research"),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Ada Byron"
    assert body["department"] == "Research"
    assert body["id"] == created["id"]


def test_replace_employee_not_found():
    response = client.put("/employees/999", json=sample_employee())
    assert response.status_code == 404


def test_update_employee_partial():
    created = client.post("/employees", json=sample_employee()).json()
    response = client.patch(f"/employees/{created['id']}", json={"salary": 90000.0})
    assert response.status_code == 200
    body = response.json()
    assert body["salary"] == 90000.0
    assert body["name"] == "Ada Lovelace"


def test_update_employee_not_found():
    response = client.patch("/employees/999", json={"salary": 1})
    assert response.status_code == 404


def test_update_employee_invalid_value():
    created = client.post("/employees", json=sample_employee()).json()
    response = client.patch(f"/employees/{created['id']}", json={"salary": -5})
    assert response.status_code == 422


def test_delete_employee():
    created = client.post("/employees", json=sample_employee()).json()
    response = client.delete(f"/employees/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/employees/{created['id']}").status_code == 404


def test_delete_employee_not_found():
    response = client.delete("/employees/999")
    assert response.status_code == 404


def test_openapi_docs_available():
    assert client.get("/openapi.json").status_code == 200
    assert client.get("/docs").status_code == 200
