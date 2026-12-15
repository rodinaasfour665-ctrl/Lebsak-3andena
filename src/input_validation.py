"""Shared validation for direct Python, Streamlit, and HTTP callers."""
from datetime import date
from io import BytesIO
from src.category_normalization import category_key, normalize_category

MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000


class InputValidationError(ValueError):
    pass


class InvalidImageError(InputValidationError):
    pass


class ImageLimitError(InvalidImageError):
    pass


def load_image(value):
    from PIL import Image, UnidentifiedImageError
    try:
        if isinstance(value, (bytes, bytearray)):
            if len(value) > MAX_IMAGE_BYTES:
                raise ImageLimitError("Image exceeds the 10 MB limit.")
            with Image.open(BytesIO(value)) as image:
                return load_image(image)
        if not isinstance(value, Image.Image):
            raise InvalidImageError("Expected image bytes or a PIL image.")
        if value.width * value.height > MAX_IMAGE_PIXELS:
            raise ImageLimitError("Image resolution is too large.")
        return value.convert("RGB")
    except ImageLimitError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as error:
        raise InvalidImageError("Invalid or unsupported image.") from error


def validate_product_inputs(product_name, product_type, description, launch_date=None):
    """Validate without changing the text encoder's original preprocessing."""
    if not isinstance(product_name, str) or not product_name.strip():
        raise InputValidationError("Please enter a product name.")
    if not isinstance(description, str) or not description.strip():
        raise InputValidationError("Please enter a product description.")
    category = normalize_category(product_type) if category_key(product_type) else ""
    if launch_date is not None:
        try:
            date.fromisoformat(str(launch_date))
        except (TypeError, ValueError) as error:
            raise InputValidationError("Launch date must be a valid ISO calendar date.") from error
    return category
