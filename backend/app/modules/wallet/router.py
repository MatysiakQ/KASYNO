from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.modules.auth.dependencies import CurrentUser, Db
from app.modules.games.wallet_port import WalletPort
from app.modules.wallet.schemas import TransactionRead, WalletRead
from app.modules.wallet.service import SqlWallet, WalletNotFound, get_balance, list_transactions

router = APIRouter(prefix="/wallet", tags=["wallet"])


def get_wallet(db: Db) -> WalletPort:
    """Dependency for game routers: ``wallet: WalletDep`` -> pass to ``play_*`` services.

    The return annotation makes mypy verify that ``SqlWallet`` satisfies ``WalletPort``.
    """
    return SqlWallet(db)


WalletDep = Annotated[WalletPort, Depends(get_wallet)]


@router.get("", response_model=WalletRead)
def read_wallet(user: CurrentUser, db: Db) -> WalletRead:
    try:
        return WalletRead(balance_grosz=get_balance(db, user.id))
    except WalletNotFound as exc:
        raise HTTPException(status_code=404, detail="Wallet not found") from exc


@router.get("/transactions", response_model=list[TransactionRead])
def read_transactions(
    user: CurrentUser,
    db: Db,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[TransactionRead]:
    rows = list_transactions(db, user.id, limit=limit, offset=offset)
    return [TransactionRead.model_validate(row) for row in rows]
