# app/product_sources.py
from typing import Optional
import httpx
from .models import Product, Ingredient
from .halal_kb import normalize_ingredient_name
from .config import OPENFOODFACTS_BASE_URL, SECONDARY_API_BASE_URL, USDA_API_KEY

async def fetch_from_openfoodfacts(barcode: str) -> Optional[Product]:
    url = f"{OPENFOODFACTS_BASE_URL}/api/v0/product/{barcode}.json"
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url)
    if r.status_code != 200:
        return None
    data = r.json()
    if data.get("status") != 1:
        return None

    p = data["product"]
    ingredients_text = p.get("ingredients_text", "") or p.get("ingredients_text_en")
    ingredients_raw = p.get("ingredients", []) or []
    ing_list: list[Ingredient] = []

    if ingredients_raw:
        for ing in ingredients_raw:
            name = ing.get("text", "")
            if not name:
                continue
            norm = normalize_ingredient_name(name)
            ing_list.append(
                Ingredient(
                    name=name,
                    normalized_name=norm
                )
            )

    product = Product(
        id=p.get("_id", barcode),
        barcode=barcode,
        name=p.get("product_name", "Unknown product"),
        brand=(p.get("brands") or "").split(",")[0].strip() if p.get("brands") else None,
        image_url=p.get("image_front_url"),
        ingredients_text=ingredients_text,
        ingredients=ing_list,
        country=(p.get("countries_en") or "").split(",")[0].strip() if p.get("countries_en") else None,
        data_sources=["OpenFoodFacts"],
        data_completeness="partial",  # will adjust after merging
    )
    return product

async def fetch_from_secondary(barcode: str) -> Optional[Product]:
    # Example: USDA FoodData Central (barcode search)
    if not USDA_API_KEY:
        return None

    params = {"api_key": USDA_API_KEY, "query": barcode, "pageSize": 1}
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(f"{SECONDARY_API_BASE_URL}/v1/foods/search", params=params)
    if r.status_code != 200:
        return None

    data = r.json()
    foods = data.get("foods", [])
    if not foods:
        return None

    f = foods[0]
    name = f.get("description", "Unknown product")
    ingredients_text = f.get("ingredients")
    ing_list: list[Ingredient] = []
    if ingredients_text:
        for raw in ingredients_text.split(","):
            raw = raw.strip()
            if not raw:
                continue
            norm = normalize_ingredient_name(raw)
            ing_list.append(
                Ingredient(
                    name=raw,
                    normalized_name=norm
                )
            )

    product = Product(
        id=str(f.get("fdcId")),
        barcode=barcode,
        name=name,
        brand=f.get("brandOwner"),
        image_url=None,
        ingredients_text=ingredients_text,
        ingredients=ing_list,
        country="US",
        data_sources=["USDA_FDC"],
        data_completeness="partial",
    )
    return product

def merge_products(primary: Optional[Product], secondary: Optional[Product]) -> Optional[Product]:
    if not primary and not secondary:
        return None
    if primary and not secondary:
        primary.data_completeness = "partial"
        return primary
    if secondary and not primary:
        secondary.data_completeness = "partial"
        return secondary

    # Merge: prefer primary, fill gaps from secondary
    assert primary and secondary
    merged = primary.copy(deep=True)
    merged.data_sources = list(set(primary.data_sources + secondary.data_sources))

    if not merged.ingredients and secondary.ingredients:
        merged.ingredients = secondary.ingredients
    if not merged.ingredients_text and secondary.ingredients_text:
        merged.ingredients_text = secondary.ingredients_text
    if not merged.country and secondary.country:
        merged.country = secondary.country
    merged.data_completeness = "complete"
    return merged
