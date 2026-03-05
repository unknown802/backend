from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os
from predict import predict_severity  # Importing your existing function

app = FastAPI(title="Stravex ML API", description="YOLOv8 Crack Severity Detection")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Point to your uploaded ONNX model
# Adjusted model path to find crack_severity.onnx if it's in a 'model' subfolder or the current folder
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(SCRIPT_DIR, "crack_severity.pt")):
    MODEL_PATH = os.path.join(SCRIPT_DIR, "crack_severity.pt")
elif os.path.exists(os.path.join(SCRIPT_DIR, "model", "crack_severity.pt")):
    MODEL_PATH = os.path.join(SCRIPT_DIR, "model", "crack_severity.pt")
else:
    MODEL_PATH = "crack_severity.pt"

@app.post("/api/predict")
async def get_prediction(
    distance: float = Form(...), 
    image: UploadFile = File(...)
):
    # 1. Save the uploaded file temporarily
    temp_file_path = f"temp_{image.filename}"
    with open(temp_file_path, "wb+") as buffer:
        shutil.copyfileobj(image.file, buffer)
    
    try:
        # 2. Run your existing predict.py logic
        # This will return the dictionary you built: {"success": True, "severity_score": ...}
        result = predict_severity(MODEL_PATH, temp_file_path, distance)
        
        # 3. Clean up the temporary image
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
            
        return result
        
    except Exception as e:
        # Ensure we clean up even if the model fails
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        return {"error": str(e)}

# ── NEW CHAT ENDPOINT ──────────────────────────────────────────────────────────
from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    is_crack_detected: bool = False
    severity_score: int = 0
    user_role: str = "CITIZEN"
    user_query: str
    platform_context: str = "Mobile App"
    image_id: Optional[str] = None
    location: Optional[dict] = None

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    query = request.user_query.lower()
    severity = request.severity_score
    is_crack = request.is_crack_detected

    # MVP Conversational Engine
    if not query or query in ["hi", "hello", "hey", "greetings"]:
        return {"response": f"Hello! I am your AI Structural Assistant. I'm currently running in MVP mode. Please ask me about structural safety, repair costs, or upload a crack image for analysis."}
    
    response_text = ""
    # Add context if there is an active image analysis
    if is_crack:
        action = 'Immediate professional inspection is advised' if severity >= 75 else 'Monitor the crack closely'
        response_text += f"[Context: Crack detected (Severity: {severity}/100) - {action}]\n\n"

    if "repair" in query or "fix" in query or "how to" in query:
        response_text += "Repair strategies depend on crack type:\n• Structural cracks: epoxy injection or carbon fibre reinforcement.\n• Settlement cracks: foundation underpinning may be needed.\n• Non-structural cracks: cosmetic filling is usually sufficient.\nAlways consult a licensed structural engineer before major repairs."
    elif "safe" in query or "danger" in query or "risk" in query:
        if is_crack:
            response_text += f"Based on the detected severity of {severity}/100, {'immediate professional inspection is strongly recommended.' if severity >= 50 else 'the structure should be monitored and inspected periodically.'}"
        else:
            response_text += "Without a visible crack image, please look for signs like diagonal wall cracks over 3mm wide, foundation shifting, or sticking doors, which indicate safety risks."
    elif "cost" in query or "price" in query or "much" in query:
        response_text += "Estimated repair costs:\n• Minor crack filling: ₹5,000–₹15,000\n• Epoxy injection: ₹15,000–₹50,000\n• Structural reinforcement: ₹1,00,000+\nGet multiple professional quotes for accuracy."
    else:
        response_text += f"As an AI Structural Engineer, I understand you are asking about '{request.user_query}'. I recommend documenting the issue with photos and measurements. Could you provide more specific details about the crack width, location, or building age?"

    return {"response": response_text.strip()}

# A simple health check route
@app.get("/")
def read_root():
    return {"status": "Stravex ML Engine is running!"}
