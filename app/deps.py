from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.db import get_conn
from app.security import decode_access_token

bearer = HTTPBearer()


def get_current_user(creds: HTTPAuthorizationCredentials = Depends(bearer)):
    user_id = decode_access_token(creds.credentials)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, email, full_name, role FROM users WHERE id = %s",
                (user_id,),
            )
            row = cur.fetchone()

    if row is None:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

    return {"id": row[0], "email": row[1], "full_name": row[2], "role": row[3]}