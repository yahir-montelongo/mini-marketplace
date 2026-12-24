from uuid import UUID

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from app.security import create_access_token, hash_password, verify_password

DATABASE_URL = "postgresql://marketplace:marketplace@localhost:5432/marketplace"

app = FastAPI(title="Mini Marketplace")


@app.get("/health")
def health():
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("SELECT 1")
    return {"status": "ok"}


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
    
@app.post("/users", response_model=UserOut, status_code=201)
def create_user(user: UserCreate):
    hashed_password = hash_password(user.password)
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO users (email, password_hash, full_name) "
                    "VALUES (%s, %s, %s) RETURNING id, email, full_name, role",
                    (user.email, hashed_password, user.full_name),
                )
                new_user = cur.fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="El correo ya está registrado")
    return UserOut(
        id=new_user[0],
        email=new_user[1],
        full_name=new_user[2],
        role=new_user[3],
    )
    
@app.post("/users/login")
def login_user(credentials: LoginIn):
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, password_hash FROM users WHERE email = %s",
                (credentials.email,),
            )
            user_record = cur.fetchone()

    if not user_record or not verify_password(credentials.password, user_record[1]):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    return {
        "access_token": create_access_token(str(user_record[0])),
        "token_type": "bearer",
    }