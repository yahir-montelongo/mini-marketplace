from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends, HTTPException

from app.db import get_conn
from app.deps import get_current_user
from app.schemas import CartItemIn, CartItemOut, CartOut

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

@router.get("", response_model=CartOut)
def get_cart(current_user: dict = Depends(get_current_user)):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT p.id, p.title, p.price_cents, ci.quantity "
                "FROM carts c "
                "JOIN cart_items ci ON ci.cart_id = c.id "
                "JOIN products p ON p.id = ci.product_id "
                "WHERE c.user_id = %s "
                "ORDER BY p.title",
                (current_user["id"],),
            )
            rows = cur.fetchall()

    items = [
        CartItemOut(
            product_id=r[0],
            title=r[1],
            unit_price_cents=r[2],
            quantity=r[3],
            subtotal_cents=r[2] * r[3],
        )
        for r in rows
    ]
    return CartOut(items=items, total_cents=sum(i.subtotal_cents for i in items))

@router.delete("/items/{product_id}", status_code=204)
def remove_item_from_cart(
    product_id: UUID,
    current_user: dict = Depends(get_current_user),
):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM cart_items "
                "WHERE product_id = %s "
                "AND cart_id = (SELECT id FROM carts WHERE user_id = %s) "
                "RETURNING product_id",
                (product_id, current_user["id"]),
            )
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="Producto no encontrado")