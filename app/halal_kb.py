# app/halal_kb.py
from typing import Dict
from .models import HalalStatus

# Simple, extendable JSON-like dict (could move to a JSON file later)
HALAL_KB: Dict[str, dict] = {
    "gelatin": {
        "status": HalalStatus.HARAM,
        "notes": "Often derived from pork or non-zabiha animal bones unless explicitly halal certified.",
        "synonyms": ["gelatine"],
        "sources": ["General fiqh consensus on porcine byproducts."]
    },
    "e120": {
        "status": HalalStatus.HARAM,
        "notes": "Cochineal / carmine, insect-derived colour.",
        "synonyms": ["carmine", "cochineal"],
        "sources": ["Additives references."]
    },
    "e471": {
        "status": HalalStatus.DOUBTFUL,
        "notes": "Mono- and diglycerides, can be from plant or animal fat.",
        "synonyms": ["mono- and diglycerides", "mono and diglycerides"],
        "sources": ["Scholarly discussions on emulsifiers."]
    },
    "e472": {
        "status": HalalStatus.DOUBTFUL,
        "notes": "Emulsifier, source (plant/animal) usually not specified.",
        "synonyms": [],
        "sources": []
    },
    "alcohol": {
        "status": HalalStatus.HARAM,
        "notes": "Ethanol used as intoxicant is haram; trace technical carriers may be disputed.",
        "synonyms": ["ethanol"],
        "sources": []
    },
    "flavour": {
        "status": HalalStatus.DOUBTFUL,
        "notes": "Natural/artificial flavouring may contain alcohol or animal-derived components.",
        "synonyms": ["flavouring", "flavor", "flavors"],
        "sources": []
    },
    "glycerin": {
        "status": HalalStatus.DOUBTFUL,
        "notes": "Can be plant- or animal-derived, often unspecified.",
        "synonyms": ["glycerol"],
        "sources": []
    },
    # Add more as needed...
}

def normalize_ingredient_name(name: str) -> str:
    return name.strip().lower()

def lookup_ingredient(name: str):
    norm = normalize_ingredient_name(name)
    for key, meta in HALAL_KB.items():
        if norm == key or norm in meta.get("synonyms", []):
            return {
                "status": meta["status"],
                "notes": meta["notes"],
                "sources": meta.get("sources", [])
            }
    return None
