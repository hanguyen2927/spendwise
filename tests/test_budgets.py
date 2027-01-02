import pytest
from fastapi.testclient import TestClient

from spendwise import main

client = TestClient(main.app)
VALID = {"category": "food", "limit": 1_000_000, "warn_at": 800_000}


@pytest.fixture(autouse=True)
def fresh_budget_repo(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main, "budget_repo", main.create_budget_repo())


# ---------- create ----------


def test_create_budget() -> None:
    # POST VALID: status, and category, limit and warn_at are correct
    # GET with the new id: status, and the same body
    response = client.post("/budgets", json=VALID)
    assert response.status_code == 201
    created = response.json()
    assert created["limit"] == 1_000_000
    assert created["category"] == "food"
    assert created["warn_at"] == 800_000
    new_item = client.get(f"/budgets/{created['id']}")
    assert new_item.status_code == 200
    assert created == new_item.json()


@pytest.mark.parametrize(
    ("warn_at", "expected_status"),
    [(999_999, 201), (1_000_000, 201), (1_000_001, 422)],
)
def test_create_checks_warn_at_against_limit(
    warn_at: int, expected_status: int
) -> None:
    # POST VALID with this warn_at: status
    response = client.post("/budgets", json={**VALID, "warn_at": warn_at})
    assert response.status_code == expected_status


def test_create_rejects_warn_at_above_limit_with_message() -> None:
    # one wrong value: status, and the exact JSON body
    response = client.post("/budgets", json={**VALID, "warn_at": 1_000_001})
    assert response.status_code == 422
    error_response = {"detail": "warn_at must not be more than limit"}
    assert error_response == response.json()


@pytest.mark.parametrize(
    ("field", "value"),
    [
        # one wrong value per case, for limit, warn_at and category
        ("limit", -5),
        ("category", "carrrr"),
        ("warn_at", "abc"),
        ("limit", 0),
        ("warn_at", 0),
    ],
)
def test_create_rejects_invalid_field(field: str, value: object) -> None:
    response = client.post("/budgets", json={**VALID, field: value})
    assert response.status_code == 422


# # ---------- list ----------


def test_list_budgets_is_empty_at_start() -> None:
    # status, and the exact JSON body
    response = client.get("/budgets")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize(
    ("url", "expected_limits"),
    [
        # no filter, category only, min_limit only (exact value and one above),
        # both filters, and no match
        ("/budgets", [1_000_000, 2_000_001, 3_000_001]),
        ("/budgets?category=food", [1_000_000]),
        ("/budgets?min_limit=3000001", [3_000_001]),
        ("/budgets?min_limit=3000002", []),
        ("/budgets?category=food&min_limit=3000000", []),
    ],
)
def test_list_budgets_filters(url: str, expected_limits: list[int]) -> None:
    # create 3 budgets with different categories and limits
    client.post("/budgets", json={**VALID, "warn_at": 300_000})
    client.post("/budgets", json={**VALID, "limit": 2_000_001, "category": "bills"})
    client.post("/budgets", json={**VALID, "limit": 3_000_001, "category": "transport"})
    # GET url: status, and the limits in the response equal expected_limits
    response = client.get(url)
    assert response.status_code == 200
    result = [item["limit"] for item in response.json()]
    assert result == expected_limits


# # ---------- get ----------


def test_get_unknown_budget() -> None:
    # B9: status, and the exact JSON body
    response = client.get("/budgets/B9")
    assert response.status_code == 404
    assert response.json() == {"detail": "Budget B9 not found"}


# # ---------- update ----------


def test_update_budget() -> None:
    # create a budget, then PUT different values: status, same id, new values
    # GET it: the same body as the PUT response
    response = client.post("/budgets", json=VALID).json()
    id = response["id"]
    updated_item = client.put(
        f"/budgets/{id}",
        json={**VALID, "limit": 1_700_000, "category": "bills", "warn_at": 300_000},
    )
    updated_response = updated_item.json()
    assert updated_item.status_code == 200
    assert updated_response["id"] == id
    assert updated_response["limit"] == 1_700_000
    assert updated_response["category"] == "bills"
    assert updated_response["warn_at"] == 300_000

    item = client.get(f"/budgets/{id}")
    assert item.status_code == 200
    assert updated_response == item.json()


def test_update_unknown_budget() -> None:
    # B9 with VALID: status, and the exact JSON body
    client.post("/budgets", json={**VALID, "warn_at": 300_000}).json()
    updated_item = client.put("/budgets/B9", json={**VALID, "limit": 1_700_000})
    assert updated_item.status_code == 404
    assert updated_item.json() == {"detail": "Budget B9 not found"}


def test_failed_update_keeps_old_budget() -> None:
    # create a budget, then PUT with warn_at above limit: status
    # GET it: the body is the same as before the PUT
    response = client.post("/budgets", json={**VALID, "warn_at": 300_000}).json()
    id = response["id"]
    response_body = client.get(f"/budgets/{id}").json()

    updated_item = client.put(f"/budgets/{id}", json={**VALID, "warn_at": 1_700_000})
    assert updated_item.status_code == 422

    response_body_after_update = client.get(f"/budgets/{id}").json()
    assert response_body == response_body_after_update


# # ---------- delete ----------


def test_delete_budget() -> None:
    # create a budget, then DELETE it: status
    # GET it: status
    response = client.post("/budgets", json=VALID).json()
    id = response["id"]
    result = client.delete(f"/budgets/{id}")
    assert result.status_code == 204
    result = client.get(f"/budgets/{id}")
    assert result.status_code == 404


def test_delete_unknown_budget() -> None:
    # B9: status, and the exact JSON body
    response = client.delete("/budgets/B9")
    assert response.status_code == 404
    assert response.json() == {"detail": "Budget B9 not found"}
