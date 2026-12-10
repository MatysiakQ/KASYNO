import uuid
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.modules.games.wallet_port import DuplicateGameRequest, InsufficientFunds
from app.modules.users.schemas import Credentials
from app.modules.users.service import register
from app.modules.wallet import service as wallet_service
from app.modules.wallet.models import GameRound, Wallet, WalletTransaction
from app.modules.wallet.service import SqlWallet, get_balance

PASSWORD = "test-password-long-enough"


def new_user(db: Session, balance: int = 0, email: str = "gracz@example.com") -> uuid.UUID:
    user = register(db, Credentials(email=email, password=PASSWORD))
    if balance:
        wallet = db.get(Wallet, user.id)
        assert wallet is not None
        wallet.balance_grosz = balance
        db.commit()
    return user.id


def ledger_sum(db: Session, user_id: uuid.UUID) -> int:
    total = db.scalar(
        select(func.coalesce(func.sum(WalletTransaction.amount_grosz), 0)).where(
            WalletTransaction.user_id == user_id
        )
    )
    return int(total or 0)


def settle(
    db: Session,
    user_id: uuid.UUID,
    stake: int,
    payout: int,
    key: uuid.UUID | None = None,
    game: str = "roulette",
) -> dict[str, object]:
    return SqlWallet(db).settle_game(
        user_id=user_id,
        game=game,
        stake_grosz=stake,
        idempotency_key=key or uuid.uuid4(),
        resolve=lambda: ({"number": 7}, payout),
    )


def test_registration_opens_empty_wallet(client: TestClient) -> None:
    creds = {"email": "nowy@example.com", "password": PASSWORD}
    assert client.post("/api/v1/auth/register", json=creds).status_code == 201
    token = client.post("/api/v1/auth/login", json=creds).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/v1/wallet", headers=headers).json() == {
        "balance_grosz": 0,
        "currency": "PLN",
    }
    assert client.get("/api/v1/wallet/transactions", headers=headers).json() == []


def test_wallet_endpoints_require_login(client: TestClient) -> None:
    assert client.get("/api/v1/wallet").status_code == 401
    assert client.get("/api/v1/wallet/transactions").status_code == 401


def test_starting_balance_is_booked_in_ledger(db: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        wallet_service, "get_settings", lambda: Settings(starting_balance_grosz=10_000)
    )
    user_id = new_user(db)
    assert get_balance(db, user_id) == 10_000
    entry = db.scalar(select(WalletTransaction))
    assert entry is not None
    assert (entry.type, entry.amount_grosz, entry.balance_after_grosz) == (
        "signup_bonus",
        10_000,
        10_000,
    )


def test_win_and_loss_update_balance_and_ledger(db: Session) -> None:
    user_id = new_user(db, balance=1_000)

    won = settle(db, user_id, stake=100, payout=3_600)
    assert won["bet"] == 100 and won["payout"] == 3_600 and won["balance"] == 4_500
    assert won["result"] == {"number": 7} and won["game"] == "roulette"
    assert {"roundId", "createdAt"} <= won.keys()

    lost = settle(db, user_id, stake=500, payout=0)
    assert lost["balance"] == 4_000

    assert get_balance(db, user_id) == 4_000
    # Opening balance was set directly in the test, so the ledger holds only the changes.
    assert ledger_sum(db, user_id) == 4_000 - 1_000
    types = list(db.scalars(select(WalletTransaction.type).order_by(WalletTransaction.created_at)))
    assert sorted(types) == ["game_payout", "game_stake", "game_stake"]


def test_api_lists_transactions_newest_first(client: TestClient, db: Session) -> None:
    creds = {"email": "historia@example.com", "password": PASSWORD}
    client.post("/api/v1/auth/register", json=creds)
    user = db.scalar(select(Wallet))
    assert user is not None
    user.balance_grosz = 1_000
    db.commit()
    settle(db, user.user_id, stake=100, payout=0)
    settle(db, user.user_id, stake=200, payout=0)
    token = client.post("/api/v1/auth/login", json=creds).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    rows = client.get("/api/v1/wallet/transactions?limit=1", headers=headers).json()
    assert len(rows) == 1
    assert rows[0]["amount_grosz"] == -200 and rows[0]["balance_after_grosz"] == 700
    assert client.get("/api/v1/wallet/transactions?limit=0", headers=headers).status_code == 422


def test_insufficient_funds_is_detected_before_resolve(db: Session) -> None:
    user_id = new_user(db, balance=99)
    called = False

    def resolve() -> tuple[dict[str, object], int]:
        nonlocal called
        called = True
        return {}, 0

    with pytest.raises(InsufficientFunds):
        SqlWallet(db).settle_game(
            user_id=user_id,
            game="slots",
            stake_grosz=100,
            idempotency_key=uuid.uuid4(),
            resolve=resolve,
        )
    assert called is False
    assert get_balance(db, user_id) == 99
    assert db.scalar(select(func.count()).select_from(GameRound)) == 0


@pytest.mark.parametrize("stake", [0, -1, True, 1.5])
def test_invalid_stake_is_rejected(db: Session, stake: int) -> None:
    user_id = new_user(db, balance=1_000)
    with pytest.raises(ValueError):
        settle(db, user_id, stake=stake, payout=0)
    assert get_balance(db, user_id) == 1_000


def test_retry_with_same_key_replays_without_charging_or_redrawing(db: Session) -> None:
    user_id = new_user(db, balance=1_000)
    key = uuid.uuid4()
    draws = 0

    def resolve() -> tuple[dict[str, object], int]:
        nonlocal draws
        draws += 1
        return {"draw": draws}, 0

    wallet = SqlWallet(db)
    first = wallet.settle_game(
        user_id=user_id, game="slots", stake_grosz=100, idempotency_key=key, resolve=resolve
    )
    second = wallet.settle_game(
        user_id=user_id, game="slots", stake_grosz=100, idempotency_key=key, resolve=resolve
    )
    assert first == second
    assert draws == 1
    assert get_balance(db, user_id) == 900

    with pytest.raises(DuplicateGameRequest):
        wallet.settle_game(
            user_id=user_id, game="slots", stake_grosz=500, idempotency_key=key, resolve=resolve
        )
    assert get_balance(db, user_id) == 900


def test_failure_inside_resolver_rolls_everything_back(db: Session) -> None:
    user_id = new_user(db, balance=1_000)

    def broken() -> tuple[dict[str, object], int]:
        raise RuntimeError("RNG exploded")

    with pytest.raises(RuntimeError):
        SqlWallet(db).settle_game(
            user_id=user_id,
            game="roulette",
            stake_grosz=100,
            idempotency_key=uuid.uuid4(),
            resolve=broken,
        )
    with pytest.raises(ValueError):
        settle(db, user_id, stake=100, payout=-5)
    with pytest.raises(TypeError):
        SqlWallet(db).settle_game(
            user_id=user_id,
            game="roulette",
            stake_grosz=100,
            idempotency_key=uuid.uuid4(),
            resolve=lambda: ({"not_json": object()}, 0),
        )
    assert get_balance(db, user_id) == 1_000
    assert db.scalar(select(func.count()).select_from(WalletTransaction)) == 0
    assert db.scalar(select(func.count()).select_from(GameRound)) == 0


postgres_only = pytest.mark.skipif(
    "sqlite" in __import__("os").getenv("TEST_DATABASE_URL", "sqlite://"),
    reason="row locks (SELECT ... FOR UPDATE) need PostgreSQL",
)


@postgres_only
def test_parallel_bets_never_overdraw(engine: Engine, db: Session) -> None:
    user_id = new_user(db, balance=1_000)
    workers = 20
    barrier = Barrier(workers)

    def bet() -> str:
        with Session(engine, expire_on_commit=False) as session:
            barrier.wait()
            try:
                settle(session, user_id, stake=100, payout=0)
            except InsufficientFunds:
                return "rejected"
            return "ok"

    with ThreadPoolExecutor(workers) as pool:
        outcomes = list(pool.map(lambda _: bet(), range(workers)))

    assert outcomes.count("ok") == 10
    assert outcomes.count("rejected") == 10
    db.expire_all()
    assert get_balance(db, user_id) == 0
    assert ledger_sum(db, user_id) == -1_000


@postgres_only
def test_parallel_retries_with_one_key_charge_once(engine: Engine, db: Session) -> None:
    user_id = new_user(db, balance=1_000)
    key = uuid.uuid4()
    workers = 10
    barrier = Barrier(workers)

    def bet() -> object:
        with Session(engine, expire_on_commit=False) as session:
            barrier.wait()
            return settle(session, user_id, stake=100, payout=250, key=key)["roundId"]

    with ThreadPoolExecutor(workers) as pool:
        round_ids = set(pool.map(lambda _: bet(), range(workers)))

    assert len(round_ids) == 1
    db.expire_all()
    assert get_balance(db, user_id) == 1_150
    assert db.scalar(select(func.count()).select_from(GameRound)) == 1


def test_roulette_settles_through_sql_wallet(db: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    from app.modules.roulette import service as roulette
    from app.modules.roulette.payouts import RouletteBet

    monkeypatch.setattr(roulette, "spin", lambda: 7)
    user_id = new_user(db, balance=1_000)
    bets = (RouletteBet("straight", (7,), 100), RouletteBet("red_black", "black", 50))

    played = roulette.play_roulette(
        SqlWallet(db), user_id=user_id, bets=bets, idempotency_key=uuid.uuid4()
    )

    assert played["game"] == "roulette" and played["bet"] == 150
    assert played["payout"] == 3_600  # 35:1 + stake back on the straight, black loses on 7
    assert played["balance"] == 1_000 - 150 + 3_600 == get_balance(db, user_id)
