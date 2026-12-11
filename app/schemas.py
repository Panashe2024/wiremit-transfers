
"""Shapes of the JSON the API accepts and returns."""

from datetime import datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field


MAX_ID = 9_223_372_036_854_775_807


class TransferStatus(str, Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class TransferCreate(BaseModel):
    """Body of POST /transfers."""

    customerId: int = Field(strict=True, gt=0, le=MAX_ID)
    recipientId: int = Field(strict=True, gt=0, le=MAX_ID)
    amount: Decimal = Field(
        ge=Decimal("10.00"),
        le=Decimal("1000.00"),
        decimal_places=2,
        examples=["100.00"],
    )


class TransferOut(BaseModel):
    """A transfer as returned by the API."""

    id: int
    customerId: int
    recipientId: int
    amount: Decimal
    fee: Decimal
    total: Decimal
    currency: str
    status: TransferStatus
    createdAt: datetime
    updatedAt: datetime
