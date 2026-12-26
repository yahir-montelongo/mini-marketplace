import psycopg
from fastapi import APIRouter, HTTPException, Depends

from app.db import get_conn
from app.schemas import LoginIn, UserCreate, UserOut
from app.security import create_access_token, hash_password, verify_password
from app.deps import get_current_user

router = APIRouter(prefix="/users", tags=["users"])

@router.post("", response_model=UserOut, status_code=201)
def create_user(user: UserCreate):
    hashed_password = hash_password(user.password)
    try:
        with get_conn() as conn:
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
    
@router.post("/login")
def login_user(credentials: LoginIn):
    with get_conn() as conn:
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
    
@router.get("/me", response_model=UserOut)
def read_me(current_user: dict = Depends(get_current_user)):
    return UserOut(**current_user)