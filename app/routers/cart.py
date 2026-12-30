import psycopg
from fastapi import APIRouter, Depends, HTTPException

from app.db import get_conn
from app.deps import get_current_user
from app.schemas import CartItemIn

router = APIRouter(prefix="/cart", tags=["cart"])


def get_or_create_cart(cur, user_id) -> object:
    cur.execute(
        "INSERT INTO carts (user_id) VALUES (%s) "
        "ON CONFLICT (user_id) DO NOTHING",
        (user_id,),
    )
    cur.execute("SELECT id FROM carts WHERE user_id = %s", (user_id,))
    return cur.fetchone()[0]

@router.post("/items", status_code=201)
def add_item_to_cart(
    item: CartItemIn,
    current_user: dict = Depends(get_current_user),
):
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cart_id = get_or_create_cart(cur, current_user["id"])
                cur.execute(
                    "INSERT INTO cart_items (cart_id, product_id, quantity) "
                    "VALUES (%s, %s, %s) "
                    "ON CONFLICT (cart_id, product_id) "
                    "DO UPDATE SET quantity = cart_items.quantity + EXCLUDED.quantity "
                    "RETURNING product_id, quantity",
                    (cart_id, item.product_id, item.quantity),
                )
                row = cur.fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    return {"product_id": row[0], "quantity": row[1]}