# app/schemas.py
from typing import Optional, List
from pydantic import BaseModel
from .models import Product, Ingredient, HalalStatus, Verdict

class AnalyzeRequest(BaseModel):
    barcode: Optional[str] = None
    manualName: Optional[str] = None

class FlaggedIngredient(BaseModel):
    name: str
    status: HalalStatus
    reason: str

class AnalyzeResponse(BaseModel):
    product: Product
    verdict: HalalStatus
    explanation: str
    confidence: str
    flaggedIngredients: List[FlaggedIngredient]
    sources: List[str]
    dataCompleteness: str
