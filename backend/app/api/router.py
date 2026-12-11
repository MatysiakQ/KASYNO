from fastapi import APIRouter

from app.modules.auth.router import router as auth_router
from app.modules.games.router import router as games_router
from app.modules.users.router import router as users_router
from app.modules.wallet.router import router as wallet_router

router = APIRouter(prefix="/api/v1")
router.include_router(auth_router)
router.include_router(users_router)
router.include_router(wallet_router)
router.include_router(games_router)
