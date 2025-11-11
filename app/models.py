# app/models.py
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel

class HalalStatus(str, Enum):
    HALAL = "HALAL"
    HARAM = "HARAM"
    DOUBTFUL = "DOUBTFUL"
    UNKNOWN = "UNKNOWN"

class Ingredient(BaseModel):
    name: str
    normalized_name: str
    status: HalalStatus = HalalStatus.UNKNOWN
    reason: Optional[str] = None
    sources: Optional[list[str]] = None

class Product(BaseModel):
    id: str
    barcode: Optional[str] = None
    name: str
    brand: Optional[str] = None
    image_url: Optional[str] = None
    ingredients_text: Optional[str] = None
    ingredients: list[Ingredient] = []
    country: Optional[str] = None
    data_sources: list[str] = []
    data_completeness: str = "partial"

class Verdict(BaseModel):
    verdict: HalalStatus
    explanation: str
    confidence: str  # "High" / "Medium" / "Low"
