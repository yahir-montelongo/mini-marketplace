from uuid import UUID
from typing import Literal
from pydantic import BaseModel, EmailStr, Field

class UserOut(BaseModel):
    id: UUID
    email: EmailStr
    full_name: str
    role: str

class LoginIn(BaseModel):
    email: EmailStr
    password: str
    
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: Literal["buyer", "seller"] = "buyer"
    

class ProductCreate(BaseModel):
    title: str
    description: str | None = None
    price_cents: int = Field(ge=0)
    stock: int = Field(default=0, ge=0)
    category_id: int | None = None

class ProductOut(BaseModel):
    id: UUID
    seller_id: UUID
    category_id: int | None
    title: str
    description: str | None
    price_cents: int
    stock: int
    is_active: bool
    
class CartItemIn(BaseModel):
    product_id: UUID
    quantity: int = Field(gt=0)

class CartItemOut(BaseModel):
    product_id: UUID
    title: str
    unit_price_cents: int
    quantity: int
    subtotal_cents: int


class CartOut(BaseModel):
    items: list[CartItemOut]
    total_cents: int
    
class OrderItemOut(BaseModel):
    product_id: UUID
    quantity: int
    unit_price_cents: int


class OrderOut(BaseModel):
    id: UUID
    status: str
    total_cents: int
    items: list[OrderItemOut]