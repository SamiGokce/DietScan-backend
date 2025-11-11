# app/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .schemas import AnalyzeRequest, AnalyzeResponse, FlaggedIngredient
from .product_sources import fetch_from_openfoodfacts, fetch_from_secondary, merge_products
from .analyzer import analyze_product

app = FastAPI(title="Halal Scanner API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest):
    if not req.barcode and not req.manualName:
        raise HTTPException(status_code=400, detail="Provide at least a barcode or manualName.")

    # For MVP: we use barcode if present, otherwise try treating manualName as barcode first or name later
    barcode = req.barcode or (req.manualName if (req.manualName or "").isdigit() else None)

    product = None
    sources = []
    if barcode:
        p1 = await fetch_from_openfoodfacts(barcode)
        p2 = await fetch_from_secondary(barcode)
        product = merge_products(p1, p2)
    # TODO: add name-based search via APIs if barcode not used

    if not product:
        raise HTTPException(status_code=404, detail="Product not found in available data sources.")

    analysis = await analyze_product(product)

    flagged = [
        FlaggedIngredient(
            name=i.name,
            status=i.status,
            reason=i.reason or "Flagged as potentially problematic."
        )
        for i in analysis["flagged_ingredients"]
    ]

    resp = AnalyzeResponse(
        product=product,
        verdict=analysis["overall_status"],
        explanation=analysis["explanation"],
        confidence=analysis["confidence"],
        flaggedIngredients=flagged,
        sources=product.data_sources + ["Internal Halal KB", "LLM Analysis"],
        dataCompleteness=product.data_completeness,
    )
    return resp

# Placeholder for future features
@app.post("/api/report-issue")
async def report_issue():
    # TODO: accept productId, userComment, etc., and store or email to admin
    return {"status": "not_implemented", "message": "Issue reporting will be added in a future version."}
