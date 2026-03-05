from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class ChatRequest(BaseModel):
    is_crack_detected: bool = False
    severity_score: int = 0
    user_role: str = "CITIZEN"
    user_query: str
    platform_context: str = "Mobile App"
    image_id: Optional[str] = None
    location: Optional[dict] = None


@router.post("/chat")
async def chat(request: ChatRequest):
    """
    AI structural assistant endpoint.
    Tries Ollama LLM first; falls back to a rule-based response if unavailable.
    """
    try:
        # Lazy import — Ollama failure won't crash the server at startup
        from app.services.llm_service import LLMService
        response = LLMService.process_request(
            is_crack_detected=request.is_crack_detected,
            severity_score=request.severity_score,
            user_role=request.user_role,
            user_query=request.user_query,
            platform_context=request.platform_context,
        )
        return {"response": response}

    except Exception as e:
        print(f"[chat] LLM unavailable ({e}), using fallback response")
        return {"response": _fallback_response(request)}


def _fallback_response(req: ChatRequest) -> str:
    score = req.severity_score
    is_crack = req.is_crack_detected
    query = req.user_query.lower()

    if "repair" in query or "fix" in query:
        return (
            "Repair strategies depend on crack type:\n\n"
            "• Structural cracks: epoxy injection or carbon fibre reinforcement.\n"
            "• Settlement cracks: foundation underpinning may be needed.\n"
            "• Non-structural cracks: cosmetic filling is usually sufficient.\n\n"
            "Always consult a licensed structural engineer before major repairs."
        )
    if "safe" in query or "danger" in query:
        return (
            f"Based on a severity score of {score}/100, "
            f"{'immediate professional inspection is strongly recommended.' if score >= 50 else 'the structure should be monitored and inspected periodically.'}"
        )
    if "cost" in query or "price" in query:
        return (
            "Estimated repair costs:\n\n"
            "• Minor crack filling: ₹5,000–₹15,000\n"
            "• Epoxy injection: ₹15,000–₹50,000\n"
            "• Structural reinforcement: ₹1,00,000+\n\n"
            "Get multiple professional quotes for accuracy."
        )

    if is_crack:
        return (
            f"A crack was detected with severity score {score}/100. "
            f"{'Immediate action is recommended — contact a structural engineer.' if score >= 75 else 'Continue monitoring and schedule a professional inspection.'} "
            f"I can answer more specific questions about repairs, safety, or costs."
        )
    return (
        "No crack was detected in the uploaded image. "
        "The structure appears visually sound. Continue routine inspections "
        "every 6 months and document any changes. Feel free to ask follow-up questions."
    )