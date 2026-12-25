from uuid import UUID

from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str


class UserOut(BaseModel):
    id: UUID
    email: EmailStr
    full_name: str
    role: str

class LoginIn(BaseModel):
    email: EmailStr
    password: str