
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from api.app.core.database import get_db


router = APIRouter(
    prefix="/api/v1/products",
    tags=["Products"],
)


# --------------------------------------------------
# PRODUCT RESPONSE SERIALIZATION
# --------------------------------------------------

def serialize_products(rows):
    """Convert database rows into JSON-compatible records."""

    products = []

    for row in rows:
        product = dict(row)

        for key, value in product.items():
            if isinstance(value, Decimal):
                product[key] = float(value)

        products.append(product)

    return products


# --------------------------------------------------
# 1. GET ALL PRODUCTS
# --------------------------------------------------

@router.get("/")
def get_products(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """Retrieve products with pagination."""

    try:
        total = db.execute(
            text("SELECT COUNT(*) FROM olist.products")
        ).scalar_one()

        result = db.execute(
            text("""
                SELECT
                    p.product_id,
                    p.product_category_name,
                    ct.product_category_name_english,
                    p.product_weight_g,
                    p.product_length_cm,
                    p.product_height_cm,
                    p.product_width_cm,
                    p.product_name_length,
                    p.product_description_length,
                    p.product_photos_qty

                FROM olist.products AS p

                LEFT JOIN olist.category_translation AS ct
                    ON p.product_category_name =
                       ct.product_category_name

                ORDER BY p.product_id

                LIMIT :limit
                OFFSET :offset
            """),
            {
                "limit": limit,
                "offset": offset,
            },
        )

        products = serialize_products(result.mappings().all())

        return {
            "count": len(products),
            "total": total,
            "limit": limit,
            "offset": offset,
            "products": products,
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Product database service unavailable.",
        )


# --------------------------------------------------
# 2. GET PRODUCT CATEGORIES
# --------------------------------------------------

@router.get("/categories")
def get_product_categories(
    db: Session = Depends(get_db),
):
    """Retrieve available product categories."""

    try:
        result = db.execute(
            text("""
                SELECT DISTINCT
                    p.product_category_name,
                    ct.product_category_name_english

                FROM olist.products AS p

                LEFT JOIN olist.category_translation AS ct
                    ON p.product_category_name =
                       ct.product_category_name

                WHERE p.product_category_name IS NOT NULL

                ORDER BY p.product_category_name
            """)
        )

        categories = [
            dict(row)
            for row in result.mappings().all()
        ]

        return {
            "count": len(categories),
            "categories": categories,
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Category database service unavailable.",
        )


# --------------------------------------------------
# 3. GET PRODUCTS BY CATEGORY
# --------------------------------------------------

@router.get("/category/{category_name}")
def get_products_by_category(
    category_name: str,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """Retrieve products using an original or English category name."""

    try:
        category_filter = """
            (
                LOWER(p.product_category_name) =
                    LOWER(:category_name)
                OR
                LOWER(ct.product_category_name_english) =
                    LOWER(:category_name)
            )
        """

        total = db.execute(
            text(f"""
                SELECT COUNT(*)

                FROM olist.products AS p

                LEFT JOIN olist.category_translation AS ct
                    ON p.product_category_name =
                       ct.product_category_name

                WHERE {category_filter}
            """),
            {"category_name": category_name},
        ).scalar_one()

        if total == 0:
            raise HTTPException(
                status_code=404,
                detail="No products found for this category.",
            )

        result = db.execute(
            text(f"""
                SELECT
                    p.product_id,
                    p.product_category_name,
                    ct.product_category_name_english,
                    p.product_weight_g,
                    p.product_length_cm,
                    p.product_height_cm,
                    p.product_width_cm,
                    p.product_name_length,
                    p.product_description_length,
                    p.product_photos_qty

                FROM olist.products AS p

                LEFT JOIN olist.category_translation AS ct
                    ON p.product_category_name =
                       ct.product_category_name

                WHERE {category_filter}

                ORDER BY p.product_id

                LIMIT :limit
                OFFSET :offset
            """),
            {
                "category_name": category_name,
                "limit": limit,
                "offset": offset,
            },
        )

        products = serialize_products(result.mappings().all())

        return {
            "category": category_name,
            "count": len(products),
            "total": total,
            "limit": limit,
            "offset": offset,
            "products": products,
        }

    except HTTPException:
        raise

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Product database service unavailable.",
        )


# --------------------------------------------------
# 4. GET PRODUCT BY ID
# --------------------------------------------------

@router.get("/{product_id}")
def get_product(
    product_id: str,
    db: Session = Depends(get_db),
):
    """Retrieve a single product using its product ID."""

    try:
        result = db.execute(
            text("""
                SELECT
                    p.product_id,
                    p.product_category_name,
                    ct.product_category_name_english,
                    p.product_weight_g,
                    p.product_length_cm,
                    p.product_height_cm,
                    p.product_width_cm,
                    p.product_name_length,
                    p.product_description_length,
                    p.product_photos_qty

                FROM olist.products AS p

                LEFT JOIN olist.category_translation AS ct
                    ON p.product_category_name =
                       ct.product_category_name

                WHERE p.product_id = :product_id
            """),
            {"product_id": product_id},
        )

        product = result.mappings().first()

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found.",
            )

        return {
            "product": serialize_products([product])[0]
        }

    except HTTPException:
        raise

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Product database service unavailable.",
        )
