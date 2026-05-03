from datetime import datetime
from typing import List
from pydantic import BaseModel, Field, ConfigDict


# ===== Product =====
class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0, description="Harga harus > 0")
    stock: int = Field(..., ge=0, description="Stok tidak boleh negatif")


class ProductUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    price: float | None = Field(None, gt=0)
    stock: int | None = Field(None, ge=0)


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price: float
    stock: int
    created_at: datetime


# ===== Transaction =====
class TransactionItemIn(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)


class TransactionCreate(BaseModel):
    items: List[TransactionItemIn] = Field(..., min_length=1)
    is_member: bool = False


class TransactionItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    quantity: int
    unit_price: float


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_member: int
    subtotal: float
    discount: float
    tax: float
    total: float
    created_at: datetime
    items: List[TransactionItemOut]
