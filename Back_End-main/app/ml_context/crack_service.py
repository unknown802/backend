"""
crack_service.py
----------------
Uses the model cached by model_loader.py (loaded once at startup)
to run YOLO classification inference on an uploaded image.
"""

import os
from app.ml_context.model_loader import load_model


def analyze_crack(image_path: str, distance: float = 50.0) -> dict:
    """
    Run crack detection on the given image path.
    Uses the YOLO model that was loaded once at server startup.
    """

    if not os.path.exists(image_path):
        raise Exception(f"Image file not found: {image_path}")

    # Get the cached model (loads it if not yet loaded)
    model = load_model()

    if model is None:
        raise Exception(
            "ML model is not loaded. Place crack_severity.pt in "
            "ml_model/export_package/model/ and restart the server."
        )

    try:
        # Run inference — no worker spawning, no CUDA DLL issues
        results = model(image_path, verbose=False)

        probs = results[0].probs
        class_names = results[0].names   # {0: 'cracked', 1: 'uncracked'} (or reversed)

        predicted_class = class_names[probs.top1].lower()
        confidence = float(probs.top1conf)

        is_crack = predicted_class == "cracked"

        if not is_crack:
            return {
                "is_crack_detected": False,
                "severity_score": 0,
                "confidence": round(confidence * 100, 1),
                "message": "No crack detected in the uploaded image."
            }

        # Find cracked class probability for severity calculation
        cracked_idx = next(
            (idx for idx, name in class_names.items() if name.lower() == "cracked"),
            probs.top1
        )
        cracked_prob = float(probs.data[cracked_idx])

        # Severity: 0–100, adjusted for camera distance
        base_severity = cracked_prob * 100
        adjusted_severity = base_severity * (distance / 50.0)
        severity_score = min(100, int(adjusted_severity))

        return {
            "is_crack_detected": True,
            "severity_score": severity_score,
            "confidence": round(confidence * 100, 1),
            "message": f"Crack detected with {round(confidence * 100, 1)}% confidence. "
                       f"Severity score: {severity_score}/100."
        }

    except Exception as e:
        raise Exception(f"Model inference failed: {str(e)}")