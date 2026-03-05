import os
from ultralytics import YOLO

MODEL_PATH = "ml_model/export_package/model/crack_severity.pt"

# Global cached model — loaded once at startup, reused for all requests
model = None


def load_model():
    """
    Load YOLO classification model once at startup.
    Returns the cached model on subsequent calls.
    """
    global model

    # Return cached model immediately if already loaded
    if model is not None:
        return model

    if not os.path.exists(MODEL_PATH):
        print(f"⚠️  ML model NOT found at '{MODEL_PATH}'")
        print("   Image analysis endpoint will return 503 until the model is added.")
        print("   Run generate_model.py to create crack_severity.pt")
        return None

    try:
        print("Loading YOLO crack detection model...")
        model = YOLO(MODEL_PATH, task="classify")
        print("YOLO model loaded successfully")
    except Exception as e:
        print(f"⚠️  ML model failed to load: {e}")
        model = None

    return model
