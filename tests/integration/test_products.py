
from decimal import Decimal
from unittest.mock import MagicMock

from sqlalchemy.exc import SQLAlchemyError

from api.app.core.database import get_db


PRODUCT_ID = "99a4788cb24856965c36a24e339b6058"


def override_database(mock_db):
    def override_get_db():
        yield mock_db

    return override_get_db


def sample_product():
    return {
        "product_id": PRODUCT_ID,
        "product_category_name": "bed_bath_table",
        "product_category_name_english": "bed_bath_table",
        "product_weight_g": Decimal("500.0"),
        "product_length_cm": Decimal("20.0"),
        "product_height_cm": Decimal("10.0"),
        "product_width_cm": Decimal("15.0"),
        "product_name_length": 40,
        "product_description_length": 200,
        "product_photos_qty": 2,
    }


def test_get_products(client):
    mock_db = MagicMock()

    count_result = MagicMock()
    count_result.scalar_one.return_value = 100

    products_result = MagicMock()
    products_result.mappings.return_value.all.return_value = [
        sample_product()
    ]

    mock_db.execute.side_effect = [count_result, products_result]

    client.app.dependency_overrides[get_db] = override_database(mock_db)

    try:
        response = client.get("/api/v1/products/?limit=10&offset=0")
    finally:
        client.app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 1
    assert data["total"] == 100
    assert data["products"][0]["product_id"] == PRODUCT_ID


def test_get_product_by_id(client):
    mock_db = MagicMock()
    result = MagicMock()
    result.mappings.return_value.first.return_value = sample_product()
    mock_db.execute.return_value = result

    client.app.dependency_overrides[get_db] = override_database(mock_db)

    try:
        response = client.get(f"/api/v1/products/{PRODUCT_ID}")
    finally:
        client.app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert response.json()["product"]["product_id"] == PRODUCT_ID


def test_product_not_found(client):
    mock_db = MagicMock()
    result = MagicMock()
    result.mappings.return_value.first.return_value = None
    mock_db.execute.return_value = result

    client.app.dependency_overrides[get_db] = override_database(mock_db)

    try:
        response = client.get("/api/v1/products/invalid_product_id")
    finally:
        client.app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 404


def test_get_product_categories(client):
    mock_db = MagicMock()
    result = MagicMock()
    result.mappings.return_value.all.return_value = [
        {
            "product_category_name": "bed_bath_table",
            "product_category_name_english": "bed_bath_table",
        }
    ]
    mock_db.execute.return_value = result

    client.app.dependency_overrides[get_db] = override_database(mock_db)

    try:
        response = client.get("/api/v1/products/categories")
    finally:
        client.app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 1
    assert data["categories"][0]["product_category_name"] == "bed_bath_table"


def test_get_products_by_category(client):
    mock_db = MagicMock()

    count_result = MagicMock()
    count_result.scalar_one.return_value = 20

    products_result = MagicMock()
    products_result.mappings.return_value.all.return_value = [
        sample_product()
    ]

    mock_db.execute.side_effect = [count_result, products_result]

    client.app.dependency_overrides[get_db] = override_database(mock_db)

    try:
        response = client.get(
            "/api/v1/products/category/bed_bath_table?limit=10&offset=0"
        )
    finally:
        client.app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    data = response.json()
    assert data["category"] == "bed_bath_table"
    assert data["count"] == 1
    assert data["total"] == 20


def test_category_not_found(client):
    mock_db = MagicMock()
    mock_db.execute.return_value.scalar_one.return_value = 0

    client.app.dependency_overrides[get_db] = override_database(mock_db)

    try:
        response = client.get(
            "/api/v1/products/category/nonexistent_category"
        )
    finally:
        client.app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 404


def test_invalid_product_pagination(client):
    response = client.get("/api/v1/products/?limit=500")

    assert response.status_code == 422


def test_product_database_unavailable(client):
    mock_db = MagicMock()
    mock_db.execute.side_effect = SQLAlchemyError("Database unavailable")

    client.app.dependency_overrides[get_db] = override_database(mock_db)

    try:
        response = client.get("/api/v1/products/")
    finally:
        client.app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 503
