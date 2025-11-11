# app/analyzer.py
from typing import List, Tuple
from .models import Product, HalalStatus, Ingredient
from .halal_kb import lookup_ingredient
from .llm_client import classify_with_llm

def strictest_status(statuses: List[HalalStatus]) -> HalalStatus:
    # Order: HARAM > DOUBTFUL > HALAL > UNKNOWN
    if any(s == HalalStatus.HARAM for s in statuses):
        return HalalStatus.HARAM
    if any(s == HalalStatus.DOUBTFUL for s in statuses):
        return HalalStatus.DOUBTFUL
    if any(s == HalalStatus.HALAL for s in statuses):
        return HalalStatus.HALAL
    return HalalStatus.UNKNOWN

async def analyze_product(product: Product):
    flagged: List[Ingredient] = []
    kb_statuses: List[HalalStatus] = []

    for ing in product.ingredients:
        meta = lookup_ingredient(ing.name)
        if meta:
            ing.status = meta["status"]
            ing.reason = meta["notes"]
            ing.sources = meta["sources"]
            kb_statuses.append(ing.status)
            if ing.status in (HalalStatus.HARAM, HalalStatus.DOUBTFUL):
                flagged.append(ing)

    ingredient_names = [i.name for i in product.ingredients]
    llm_result = await classify_with_llm(product.name, ingredient_names)

    llm_overall: HalalStatus = llm_result["overall_status"]
    llm_confidence: str = llm_result["confidence"]
    llm_explanation: str = llm_result["explanation"]

    # Combine statuses – strictest between KB and LLM
    combined_statuses = kb_statuses + [llm_overall]
    overall_status = strictest_status(combined_statuses) if combined_statuses else llm_overall

    # Build flagged ingredient list from KB + (optionally) LLM heuristic
    if not flagged:
        # if KB found nothing but LLM flagged (stub currently doesn't), you’d merge here
        pass

    # Confidence heuristic
    if overall_status == HalalStatus.HARAM:
        confidence = "High" if llm_confidence == "High" else "Medium"
    elif overall_status == HalalStatus.DOUBTFUL:
        confidence = "Medium"
    else:
        confidence = llm_confidence

    explanation = (
        f"{llm_explanation} "
        "This assessment is based on available ingredient data and common Islamic dietary guidance, "
        "and may not be 100% accurate."
    )

    return {
        "overall_status": overall_status,
        "flagged_ingredients": flagged,
        "explanation": explanation,
        "confidence": confidence
    }
