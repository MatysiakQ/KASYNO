import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class WalletRead(BaseModel):
    balance_grosz: int
    currency: str = "PLN"


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    type: str
    amount_grosz: int
    balance_after_grosz: int
    operation_id: uuid.UUID
    created_at: datetime
