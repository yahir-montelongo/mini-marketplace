import psycopg
from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID
from app.db import get_conn
from app.deps import get_current_user
from app.schemas import ProductCreate, ProductOut

router = APIRouter(prefix="/products", tags=["products"])

PRODUCT_COLUMNS = (
    "id, seller_id, category_id, title, description, "
    "price_cents, stock, is_active"
)


def row_to_product(row) -> ProductOut:
    return ProductOut(
        id=row[0],
        seller_id=row[1],
        category_id=row[2],
        title=row[3],
        description=row[4],
        price_cents=row[5],
        stock=row[6],
        is_active=row[7],
    )


@router.post("", response_model=ProductOut, status_code=201)
def create_product(
    product: ProductCreate,
    current_user: dict = Depends(get_current_user),
):
    if current_user["role"] != "seller":
        raise HTTPException(
            status_code=403, detail="Solo los vendedores pueden crear productos"
        )
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO products "
                    "(seller_id, category_id, title, description, price_cents, stock) "
                    "VALUES (%s, %s, %s, %s, %s, %s) "
                    "RETURNING " + PRODUCT_COLUMNS,
                    (
                        current_user["id"],
                        product.category_id,
                        product.title,
                        product.description,
                        product.price_cents,
                        product.stock,
                    ),
                )
                row = cur.fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(status_code=422, detail="La categoría no existe")

    return row_to_product(row)


@router.get("", response_model=list[ProductOut])
def list_products():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT " + PRODUCT_COLUMNS + " FROM products "
                "WHERE is_active = TRUE ORDER BY created_at DESC"
            )
            rows = cur.fetchall()

    return [row_to_product(r) for r in rows]

@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: UUID):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
    "SELECT " + PRODUCT_COLUMNS + " FROM products "
    "WHERE id = %s AND is_active = TRUE",
    (product_id,),
)
            row = cur.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    return row_to_product(row)