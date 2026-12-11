import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.roulette import service as roulette_service
from app.modules.wallet.models import Wallet

PASSWORD = "test-password-long-enough"


@pytest.fixture
def player(client: TestClient, db: Session) -> dict[str, str]:
    creds = {"email": "gracz@example.com", "password": PASSWORD}
    assert client.post("/api/v1/auth/register", json=creds).status_code == 201
    wallet = db.scalar(select(Wallet))
    assert wallet is not None
    wallet.balance_grosz = 1_000
    db.commit()
    token = client.post("/api/v1/auth/login", json=creds).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def key() -> dict[str, str]:
    return {"Idempotency-Key": str(uuid.uuid4())}


def test_roulette_spin_settles_through_wallet(
    client: TestClient, player: dict[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(roulette_service, "spin", lambda: 7)
    body = {
        "bets": [
            {"kind": "straight", "selection": [7], "stake_grosz": 100},
            {"kind": "red_black", "selection": "black", "stake_grosz": 50},
        ]
    }
    response = client.post("/api/v1/games/roulette/spin", json=body, headers=player | key())
    assert response.status_code == 200, response.text
    round_ = response.json()
    assert round_["game"] == "roulette" and round_["bet"] == 150
    assert round_["result"]["result"] == 7 and round_["payout"] == 3_600
    assert round_["balance"] == 1_000 - 150 + 3_600
    assert client.get("/api/v1/wallet", headers=player).json()["balance_grosz"] == 4_450


def test_slot_spin_charges_stake_and_returns_grid(
    client: TestClient, player: dict[str, str]
) -> None:
    response = client.post(
        "/api/v1/games/slots/spin", json={"stake_grosz": 100}, headers=player | key()
    )
    assert response.status_code == 200, response.text
    round_ = response.json()
    assert round_["game"] == "slots" and round_["bet"] == 100
    assert len(round_["result"]["grid"]) == 3
    assert round_["balance"] == 1_000 - 100 + round_["payout"]


def test_retry_with_same_key_returns_same_round(client: TestClient, player: dict[str, str]) -> None:
    headers = player | key()
    first = client.post("/api/v1/games/slots/spin", json={"stake_grosz": 100}, headers=headers)
    second = client.post("/api/v1/games/slots/spin", json={"stake_grosz": 100}, headers=headers)
    assert first.json() == second.json()
    other = client.post("/api/v1/games/slots/spin", json={"stake_grosz": 200}, headers=headers)
    assert other.status_code == 409


def test_insufficient_funds_is_409(client: TestClient, player: dict[str, str]) -> None:
    response = client.post(
        "/api/v1/games/slots/spin", json={"stake_grosz": 5_000}, headers=player | key()
    )
    assert response.status_code == 409
    assert client.get("/api/v1/wallet", headers=player).json()["balance_grosz"] == 1_000


@pytest.mark.parametrize(
    ("path", "body"),
    [
        ("/api/v1/games/slots/spin", {"stake_grosz": 1}),  # below slot minimum
        ("/api/v1/games/slots/spin", {"stake_grosz": "100"}),  # money must be a number
        ("/api/v1/games/roulette/spin", {"bets": []}),
        (
            "/api/v1/games/roulette/spin",
            {"bets": [{"kind": "split", "selection": [1, 5], "stake_grosz": 100}]},
        ),
        (
            "/api/v1/games/roulette/spin",
            {"bets": [{"kind": "magic", "selection": "x", "stake_grosz": 100}]},
        ),
    ],
)
def test_invalid_requests_are_422(
    client: TestClient, player: dict[str, str], path: str, body: dict[str, object]
) -> None:
    assert client.post(path, json=body, headers=player | key()).status_code == 422
    assert client.get("/api/v1/wallet", headers=player).json()["balance_grosz"] == 1_000


def test_spin_requires_login_and_idempotency_key(
    client: TestClient, player: dict[str, str]
) -> None:
    body = {"stake_grosz": 100}
    assert client.post("/api/v1/games/slots/spin", json=body, headers=key()).status_code == 401
    assert client.post("/api/v1/games/slots/spin", json=body, headers=player).status_code == 422
