"""
image_routes.py — POST /api/analyze-image
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
import uuid
import os

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/analyze-image")
async def analyze_image(file: UploadFile = File(...)):

    image_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{image_id}.jpg")

    # Save uploaded file
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Lazy import so that a broken crack_service never prevents server startup
    try:
        from app.ml_context.crack_service import analyze_crack
    except Exception as import_err:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=503,
            detail=f"ML service failed to load: {import_err}"
        )

    try:
        result = analyze_crack(file_path)
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=503,
            detail=f"Analysis failed: {str(e)}"
        )

    return {
        "image_id": image_id,
        "analysis": result
    }
