import random

# temporary mock until we connect your real model

def detect_crack(image_path: str):

    # later this will load your ML model
    # and run inference

    result = {
        "is_crack_detected": True,
        "severity_score": random.randint(40, 90)
    }

    return result