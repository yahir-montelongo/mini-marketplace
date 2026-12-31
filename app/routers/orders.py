from fastapi import APIRouter, Depends, HTTPException

from app.db import get_conn
from app.deps import get_current_user
from app.schemas import OrderItemOut, OrderOut

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("", response_model=OrderOut, status_code=201)
def create_order(current_user: dict = Depends(get_current_user)):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT p.id, p.price_cents, p.stock, ci.quantity "
                "FROM carts c "
                "JOIN cart_items ci ON ci.cart_id = c.id "
                "JOIN products p ON p.id = ci.product_id "
                "WHERE c.user_id = %s AND p.is_active = TRUE "
                "FOR UPDATE OF p",
                (current_user["id"],),
            )
            rows = cur.fetchall()

            if not rows:
                raise HTTPException(status_code=400, detail="El carrito está vacío")

            for product_id, price_cents, stock, quantity in rows:
                if quantity > stock:
                    raise HTTPException(
                        status_code=409,
                        detail=f"Stock insuficiente para el producto {product_id}",
                    )

            total_cents = sum(r[1] * r[3] for r in rows)
            cur.execute(
                "INSERT INTO orders (buyer_id, total_cents) "
                "VALUES (%s, %s) RETURNING id, status",
                (current_user["id"], total_cents),
            )
            order_id, status = cur.fetchone()

            for product_id, price_cents, stock, quantity in rows:
                cur.execute(
                    "INSERT INTO order_items "
                    "(order_id, product_id, quantity, unit_price_cents) "
                    "VALUES (%s, %s, %s, %s)",
                    (order_id, product_id, quantity, price_cents),
                )
                cur.execute(
                    "UPDATE products SET stock = stock - %s WHERE id = %s",
                    (quantity, product_id),
                )

            cur.execute(
                "DELETE FROM cart_items "
                "WHERE cart_id = (SELECT id FROM carts WHERE user_id = %s)",
                (current_user["id"],),
            )

    return OrderOut(
        id=order_id,
        status=status,
        total_cents=total_cents,
        items=[
            OrderItemOut(product_id=r[0], quantity=r[3], unit_price_cents=r[1])
            for r in rows
        ],
    )