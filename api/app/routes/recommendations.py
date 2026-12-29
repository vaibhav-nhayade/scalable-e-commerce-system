
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
import pandas as pd

from src.recommendation.popularity import get_top_products
from src.recommendation.collaborative_filtering import (
    get_collaborative_recommendations,
)
from src.recommendation.item_similarity import (
    get_item_based_recommendations,
    get_similar_products,
)
from src.recommendation.hybrid_recommender import (
    get_hybrid_recommendations,
)


router = APIRouter(
    prefix="/api/v1/recommendations",
    tags=["Recommendations"],
)


def dataframe_to_records(dataframe: pd.DataFrame) -> list:
    """Convert a DataFrame into JSON-safe Python records."""

    if dataframe.empty:
        return []

    records = dataframe.to_dict(orient="records")
    cleaned_records = []

    for record in records:
        cleaned_record = {}

        for key, value in record.items():
            if pd.isna(value):
                cleaned_record[key] = None
            elif hasattr(value, "item"):
                cleaned_record[key] = value.item()
            else:
                cleaned_record[key] = value

        cleaned_records.append(cleaned_record)

    return cleaned_records


def handle_recommendation_error(error: Exception):
    """Translate recommendation errors into HTTP responses."""

    if isinstance(error, ValueError):
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    if isinstance(error, SQLAlchemyError):
        raise HTTPException(
            status_code=503,
            detail="Recommendation database service unavailable.",
        )

    raise HTTPException(
        status_code=500,
        detail="An unexpected recommendation error occurred.",
    )


@router.get("/popular")
def popular_recommendations(
    top_n: int = Query(default=10, ge=1, le=100),
):
    """Return the most popular products."""

    try:
        recommendations = get_top_products(top_n=top_n)

        return {
            "recommendation_type": "popularity",
            "count": len(recommendations),
            "recommendations": dataframe_to_records(
                recommendations
            ),
        }

    except (ValueError, SQLAlchemyError) as error:
        handle_recommendation_error(error)


@router.get("/customers/{customer_id}/hybrid")
def hybrid_recommendations(
    customer_id: str,
    top_n: int = Query(default=10, ge=1, le=100),
    top_k: int = Query(default=20, ge=1, le=100),
):
    """Return personalized hybrid recommendations."""

    try:
        recommendations = get_hybrid_recommendations(
            customer_unique_id=customer_id,
            top_n=top_n,
            top_k=top_k,
        )

        return {
            "customer_id": customer_id,
            "recommendation_type": "hybrid",
            "count": len(recommendations),
            "recommendations": dataframe_to_records(
                recommendations
            ),
        }

    except (ValueError, SQLAlchemyError) as error:
        handle_recommendation_error(error)


@router.get("/customers/{customer_id}/collaborative")
def collaborative_recommendations(
    customer_id: str,
    top_n: int = Query(default=10, ge=1, le=100),
    top_k: int = Query(default=20, ge=1, le=100),
):
    """Return user-based collaborative recommendations."""

    try:
        recommendations = get_collaborative_recommendations(
            customer_unique_id=customer_id,
            top_n=top_n,
            top_k=top_k,
        )

        return {
            "customer_id": customer_id,
            "recommendation_type": "collaborative_filtering",
            "count": len(recommendations),
            "recommendations": dataframe_to_records(
                recommendations
            ),
        }

    except (ValueError, SQLAlchemyError) as error:
        handle_recommendation_error(error)


@router.get("/customers/{customer_id}/items")
def item_based_recommendations(
    customer_id: str,
    top_n: int = Query(default=10, ge=1, le=100),
):
    """Return item-item collaborative recommendations."""

    try:
        recommendations = get_item_based_recommendations(
            customer_unique_id=customer_id,
            top_n=top_n,
        )

        return {
            "customer_id": customer_id,
            "recommendation_type": "item_based",
            "count": len(recommendations),
            "recommendations": dataframe_to_records(
                recommendations
            ),
        }

    except (ValueError, SQLAlchemyError) as error:
        handle_recommendation_error(error)


@router.get("/products/{product_id}/similar")
def similar_products(
    product_id: str,
    top_n: int = Query(default=10, ge=1, le=100),
):
    """Return products similar to a selected product."""

    try:
        recommendations = get_similar_products(
            product_id=product_id,
            top_n=top_n,
        )

        return {
            "product_id": product_id,
            "recommendation_type": "similar_products",
            "count": len(recommendations),
            "recommendations": dataframe_to_records(
                recommendations
            ),
        }

    except (ValueError, SQLAlchemyError) as error:
        handle_recommendation_error(error)
