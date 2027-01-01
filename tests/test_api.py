from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from spendwise import main
from spendwise.main import app

client = TestClient(app)
VALID = {"amount": 45_000, "category": "food", "spent_on": "2026-12-30"}
TOMORROW = str(date.today() + timedelta(days=1))


@pytest.fixture(autouse=True)
def fresh_repo(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main, "repo", main.create_repo())


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize(
    ("url", "expected_ids"),
    [
        ("/expenses", ["E1", "E2", "E3"]),
        ("/expenses?category=food", ["E1"]),
        ("/expenses?min_amount=120000", ["E2", "E3"]),
        ("/expenses?min_amount=120001", ["E3"]),
        ("/expenses?category=food&min_amount=120000", []),
    ],
)
def test_list_expenses(url: str, expected_ids: list[str]) -> None:
    # status is 200, and the ids in the response equal expected_ids
    response = client.get(url)
    assert response.status_code == 200
    ids = [item["id"] for item in response.json()]
    assert ids == expected_ids


def test_list_expenses_rejects_unknown_category() -> None:
    # category=foood: status is 422
    response = client.get("/expenses?category=fooood")
    assert response.status_code == 422


def test_get_expense_returns_one_expense() -> None:
    # E1: status is 200, and the whole JSON body is correct
    response = client.get("/expenses/E1")
    json = {
        "id": "E1",
        "amount": 50000,
        "category": "food",
        "spent_on": "2026-12-28",
        "note": "",
    }
    assert response.json() == json
    assert response.status_code == 200


def test_get_unknown_expense_returns_404() -> None:
    # E9: status is 404, and the exact JSON body
    response = client.get("/expenses/E9")
    error_response = {"detail": "Expense E9 not found"}
    assert response.status_code == 404
    assert response.json() == error_response


def test_create_expense() -> None:
    # POST VALID: status is 201, and amount, category, spent_on, note are correct
    # GET with the new id: status is 200, and the same body
    response = client.post("/expenses", json={**VALID, "note": "lunch"})
    assert response.status_code == 201
    created = response.json()
    assert created["amount"] == 45_000
    assert created["category"] == "food"
    assert created["spent_on"] == "2026-12-30"
    assert created["note"] == "lunch"
    new_item = client.get(f"/expenses/{created['id']}")
    assert new_item.status_code == 200
    assert created == new_item.json()


def test_create_rejects_zero_amount() -> None:
    # one wrong value: status is 422
    response = client.post("/expenses", json={**VALID, "amount": 0})
    assert response.status_code == 422


def test_create_rejects_future_date() -> None:
    # TOMORROW: status is 422, and the exact JSON body
    response = client.post("/expenses", json={**VALID, "spent_on": TOMORROW})
    error_response = {"detail": "spent_on must not be in the future"}
    assert response.status_code == 422
    assert response.json() == error_response


def test_update_expense() -> None:
    # PUT E1 with VALID: status is 200, id is still "E1", new amount
    # GET E1: the same body as the PUT response
    updated_item = client.put("/expenses/E1", json={**VALID, "note": "lunch"})
    updated_response = updated_item.json()
    assert updated_item.status_code == 200
    assert updated_response["id"] == "E1"
    assert updated_response["amount"] == 45_000
    assert updated_response["note"] == "lunch"

    item = client.get("/expenses/E1")
    assert item.status_code == 200
    assert updated_response == item.json()


def test_update_unknown_expense_returns_404() -> None:
    # PUT E9 with VALID: status is 404, and the exact JSON body
    response = client.put("/expenses/E9", json=VALID)
    error_response = {"detail": "Expense E9 not found"}
    assert response.status_code == 404
    assert response.json() == error_response


def test_update_rejects_future_date() -> None:
    # PUT E1 with TOMORROW: status is 422
    # GET E1: amount is still 50_000
    error = client.put("/expenses/E1", json={**VALID, "spent_on": TOMORROW})
    error_response = {"detail": "spent_on must not be in the future"}
    assert error.status_code == 422
    assert error.json() == error_response

    item = client.get("/expenses/E1")
    assert item.status_code == 200
    assert item.json()["amount"] == 50_000


def test_delete_expense() -> None:
    # DELETE E1: status is 204
    # DELETE E1 again: status is 404
    result = client.delete("/expenses/E1")
    assert result.status_code == 204
    result = client.delete("/expenses/E1")
    assert result.status_code == 404
