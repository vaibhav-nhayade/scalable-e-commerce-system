
from pydantic import BaseModel, ConfigDict, Field


class ErrorDetail(BaseModel):
    """Standard API error details."""

    code: int = Field(..., ge=400, le=599)
    message: str


class ErrorResponse(BaseModel):
    """Standard API error response."""

    error: ErrorDetail


class ValidationErrorItem(BaseModel):
    """Details of an individual validation error."""

    field: str
    message: str
    error_type: str


class ValidationErrorResponse(BaseModel):
    """Structured request validation error response."""

    error: ErrorDetail
    details: list[ValidationErrorItem]


class ProductResponse(BaseModel):
    """Product response schema."""

    model_config = ConfigDict(from_attributes=True)

    product_id: str
    product_category_name: str | None = None
    product_category_name_english: str | None = None
    product_weight_g: float | None = None
    product_length_cm: float | None = None
    product_height_cm: float | None = None
    product_width_cm: float | None = None
    product_name_length: int | None = None
    product_description_length: int | None = None
    product_photos_qty: int | None = None
