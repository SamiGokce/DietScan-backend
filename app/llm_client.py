# app/llm_client.py
from typing import Any, Dict, List
from .config import LLM_API_KEY, LLM_MODEL
from .models import HalalStatus

# Pseudocode / simple stub – replace with real API call (e.g., OpenAI, etc.)
async def classify_with_llm(product_name: str, ingredients: List[str]) -> Dict[str, Any]:
    """
    In production, call your LLM provider here.
    For now, we simulate a reasonable response structure.
    """
    # Simple heuristic placeholder:
    lower_list = [i.lower() for i in ingredients]
    if any("gelatin" in i for i in lower_list) or any("alcohol" in i for i in lower_list):
        overall = HalalStatus.HARAM
        confidence = "High"
        explanation = "Contains ingredients commonly considered haram, such as gelatin or alcohol."
    elif any("flavour" in i or "flavor" in i for i in lower_list):
        overall = HalalStatus.DOUBTFUL
        confidence = "Medium"
        explanation = "Contains ambiguous flavourings which can sometimes include haram components."
    else:
        overall = HalalStatus.HALAL
        confidence = "Medium"
        explanation = "No obviously haram or doubtful ingredients detected based on the list provided."

    per_ingredient = []
    for ing in ingredients:
        per_ingredient.append({
            "name": ing,
            "status": overall if overall != HalalStatus.HALAL else HalalStatus.HALAL,
            "reason": "Heuristic LLM stub decision."
        })

    return {
        "overall_status": overall,
        "confidence": confidence,
        "explanation": explanation,
        "ingredients": per_ingredient
    }
