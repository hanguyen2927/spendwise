import pytest
from fastapi.testclient import TestClient

from spendwise.main import app

client = TestClient(app)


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
