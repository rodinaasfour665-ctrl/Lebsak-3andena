"""Optional FastAPI adapter over the same Python services used by Streamlit."""
from datetime import date
from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from src import services
from src.runtime import INFERENCE_LOCK
from src.category_normalization import (
    CategoryError, normalize_category as _normalize_category,
    load_categories, load_category_lookup, category_key, flexible_category_key,
)
from src.input_validation import (
    InputValidationError, InvalidImageError, ImageLimitError,
    MAX_IMAGE_BYTES, MAX_IMAGE_PIXELS, load_image,
)

app = FastAPI(title="TrendPilot API", version="1.1.0",
              description="Multimodal Fashion Demand Forecasting and Inventory Planning")


def category_error_detail(error):
    detail = {"message": str(error), "received_category": error.value}
    if error.matches:
        detail["possible_categories"] = list(error.matches)
    return detail


def normalize_category(value):
    """Backward-compatible HTTP adapter; all matching lives in the domain module."""
    try:
        return _normalize_category(value)
    except CategoryError as error:
        raise HTTPException(status_code=422, detail=category_error_detail(error)) from error


@app.exception_handler(CategoryError)
async def category_error_handler(request, error):
    return JSONResponse(status_code=422, content={"detail": category_error_detail(error)})


@app.exception_handler(InputValidationError)
async def input_error_handler(request, error):
    status = 413 if isinstance(error, ImageLimitError) else 400 if isinstance(error, InvalidImageError) else 422
    return JSONResponse(status_code=status, content={"detail": str(error)})


def load_uploaded_image(file):
    return load_image(file.file.read(MAX_IMAGE_BYTES + 1))


@app.get("/api/health")
def health():
    return {"status": "online", "application": "TrendPilot", "version": "1.1.0",
            "execution_mode": "CPU", "offline_model_loading": True}


@app.get("/api/categories")
def categories():
    classes = services.supported_categories()
    return {"total": len(classes), "categories": list(classes)}


@app.post("/api/recognize")
def recognize(image: UploadFile = File(...)):
    return services.recognize_product(load_uploaded_image(image), top_k=3)


@app.post("/api/validate")
def validate(image: UploadFile = File(...), product_name: str = Form(...),
             product_type: str = Form(...), description: str = Form(...)):
    return services.check_product_consistency(load_uploaded_image(image), product_name,
                                               product_type, description)


@app.post("/api/forecast")
def forecast(image: UploadFile = File(...), product_name: str = Form(...),
             product_type: str = Form(""), description: str = Form(...),
             launch_date: date = Form(...), category_confirmed: bool = Form(False),
             review_acknowledged: bool = Form(False)):
    return services.predict_validated_product(
        load_uploaded_image(image), product_name, product_type, description,
        launch_date.isoformat(), category_confirmed=category_confirmed,
        review_acknowledged=review_acknowledged)
