"""
test_server.py — Standalone minimal FastAPI server for testing.
Run: python test_server.py
Then test from phone: POST http://localhost:8000/api/analyze-image
"""
import uvicorn
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import uuid, os

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/")
def root():
    return {"status": "test server running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/analyze-image")
async def analyze_image(file: UploadFile = File(...)):
    image_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{image_id}.jpg")
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Try to load real ML model, fallback to mock
    try:
        from app.ml_context.model_loader import load_model
        model = load_model()
        if model:
            results = model(file_path, verbose=False)
            probs = results[0].probs
            class_names = results[0].names
            predicted = class_names[probs.top1].lower()
            conf = float(probs.top1conf)
            is_crack = predicted == "cracked"
            severity = int(conf * 100) if is_crack else 0
            return {
                "image_id": image_id,
                "analysis": {
                    "is_crack_detected": is_crack,
                    "severity_score": severity,
                    "confidence": round(conf * 100, 1),
                    "message": f"{'Crack detected' if is_crack else 'No crack'} ({round(conf*100,1)}% confidence)"
                }
            }
    except Exception as e:
        print(f"[ML] Skipping model: {e}")

    # Mock fallback
    return {
        "image_id": image_id,
        "analysis": {
            "is_crack_detected": True,
            "severity_score": 62,
            "confidence": 78.5,
            "message": "Mock: Crack detected (model not loaded)"
        }
    }


@app.post("/api/chat")
async def chat(request: dict):
    query = request.get("user_query", "")
    severity = request.get("severity_score", 0)
    is_crack = request.get("is_crack_detected", False)

    # Try real Ollama, fallback to mock
    try:
        from app.llm.llm_service import LLMService
        service = LLMService()
        response = service.generate_response(query)
        return {"response": response}
    except Exception:
        pass

    # Mock response
    if is_crack:
        return {
            "response": f"Based on the structural analysis with severity score {severity}/100: "
                        f"{'Immediate professional inspection is recommended.' if severity > 50 else 'Monitor the crack closely and document changes.'} "
                        f"You asked: {query}"
        }
    return {
        "response": f"No crack was detected in the image. The structure appears sound. "
                    f"Continue routine inspections. You asked: {query}"
    }


if __name__ == "__main__":
    print("\n=== Stravex Test Server ===")
    print("Routes:")
    print("  GET  /health")
    print("  POST /api/analyze-image")
    print("  POST /api/chat")
    print("\nStarting on 0.0.0.0:8000 ...\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
