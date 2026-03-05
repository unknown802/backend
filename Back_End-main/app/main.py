from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Stravex AI Infrastructure Monitoring API",
    description="AI backend for crack detection, severity analysis, and structural insights",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False, # Must be False if allow_origins=["*"]
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Include routers safely (import errors won't crash the server) ──────────────

import traceback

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

@app.post("/api/chat", tags=["AI Chat"])
async def chat_endpoint(request: ChatRequest):
    query = request.user_query.lower()
    severity = request.severity_score
    is_crack = request.is_crack_detected

    try:
        from app.services.llm_service import LLMService
        response = LLMService.process_request(
            is_crack_detected=is_crack,
            severity_score=severity,
            user_role=request.user_role,
            user_query=request.user_query,
            platform_context=request.platform_context,
        )
        return {"response": response}
    except Exception as e:
        print(f"[chat] LLM Server unavailable ({e}) - serving MVP conversational response")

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

try:
    from app.routes.image_routes import router as image_router
    app.include_router(image_router, prefix="/api", tags=["Image Analysis"])
    print("[startup] ✅ Image router registered at /api/analyze-image")
except Exception as e:
    print(f"[startup] ❌ Image router failed: {e}")
    traceback.print_exc()


# ── Startup event ──────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    print("\n---- STRAVEX SERVER STARTING ----\n")

    # Load RAG knowledge base
    try:
        from app.rag.load_knowledge import load_knowledge_base
        load_knowledge_base()
        print("[startup] RAG knowledge base loaded")
    except Exception as e:
        print(f"[startup] RAG loading skipped: {e}")

    # Load YOLO crack model
    try:
        from app.ml_context.model_loader import load_model
        load_model()
        print("[startup] YOLO crack model loaded")
    except Exception as e:
        print(f"[startup] ML model skipped: {e}")

    print("\n---- SERVER READY ----\n")


# ── Root & health ──────────────────────────────────────────────────────────────

@app.get("/")
def root():
    routes = [r.path for r in app.routes if hasattr(r, "methods")]
    return {"service": "Stravex AI Backend", "status": "running", "routes": routes}


@app.get("/health")
def health():
    return {"status": "healthy"}