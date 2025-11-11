# app/config.py
import os
from dotenv import load_dotenv

load_dotenv()

OPENFOODFACTS_BASE_URL = "https://world.openfoodfacts.org"
SECONDARY_API_BASE_URL = "https://api.nal.usda.gov/fdc"  # example: USDA FDC
USDA_API_KEY = os.getenv("USDA_API_KEY", "")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")  # e.g. OpenAI key
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4.1-mini")
