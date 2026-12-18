from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import Optional
from datetime import datetime

class RegisterIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=140)
    business_name: str = Field(min_length=2, max_length=140)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
class UserOut(BaseModel):
    id: int; full_name: str; email: EmailStr; business_id: int; business_name: str
class ProductIn(BaseModel):
    name: str = Field(min_length=1, max_length=140)
    sku: str = Field(min_length=1, max_length=60)
    category: str = Field(default="General", max_length=80)
    price: float = Field(gt=0, le=1000000000)
    cost: float = Field(default=0, ge=0, le=1000000000)
    stock: int = Field(default=0, ge=0, le=100000000)
class ProductOut(ProductIn):
    id: int
    model_config = ConfigDict(from_attributes=True)
class SaleIn(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=1000000)
    unit_price: Optional[float] = Field(default=None, gt=0, le=1000000000)
class SaleOut(BaseModel):
    id: int; product_name: str; quantity: int; unit_price: float; total: float; created_at: str
class ExpenseIn(BaseModel):
    title: str = Field(min_length=1, max_length=140)
    category: str = Field(default="General", max_length=80)
    amount: float = Field(gt=0, le=1000000000)
    note: str = Field(default="", max_length=1000)
class ExpenseOut(BaseModel):
    id: int; title: str; category: str; amount: float; note: str; created_at: datetime
class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    language: str = "en"
