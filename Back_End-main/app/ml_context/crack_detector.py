import onnxruntime as ort
import numpy as np
import cv2
from PIL import Image


MODEL_PATH = "ml_model/export_package/model/crack_severity.onnx"

# Load model once
session = ort.InferenceSession(MODEL_PATH)


def preprocess(image_path):

    img = cv2.imread(image_path)
    img = cv2.resize(img, (224, 224))

    img = img.astype(np.float32) / 255.0
    img = np.transpose(img, (2, 0, 1))
    img = np.expand_dims(img, axis=0)

    return img


def analyze_image(image_path):

    input_tensor = preprocess(image_path)

    input_name = session.get_inputs()[0].name

    outputs = session.run(None, {input_name: input_tensor})

    prediction = outputs[0][0]

    crack_probability = float(prediction[0])
    severity_score = int(prediction[1] * 100)

    return {
        "is_crack_detected": crack_probability > 0.5,
        "severity_score": severity_score
    }