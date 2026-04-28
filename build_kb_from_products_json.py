import sys
import os

# FORCE PROJECT ROOT INTO PYTHON PATH
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import json
import pandas as pd
import uuid
import sys
import os

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(PROJECT_ROOT)

from normalization.ingredient_normalization import normalize_ingredient

# =========================
# CONFIG
# =========================
INPUT_JSON = "output/products.json"
OUT_DIR = "knowledge_base/source_incidecoder/"
SOURCE_NAME = "incidecoder"

os.makedirs(OUT_DIR, exist_ok=True)

# =========================
# LOAD JSON
# =========================
with open(INPUT_JSON, "r", encoding="utf-8") as f:
    data = json.load(f)

products_rows = []
ingredients_dict = {}   # normalized_name -> ingredient_id
product_ingredient_rows = []

# =========================
# PROCESS PRODUCTS
# =========================
for product in data:
    product_id = f"P_{uuid.uuid4().hex[:8]}"

    products_rows.append([
        product_id,
        product.get("product_name", ""),
        "",                     # brand (not present → keep empty)
        "skincare",             # category
        SOURCE_NAME,
        product.get("product_url", ""),
        product.get("image_url", "")
    ])

    for ing in product.get("ingredients", []):
        raw_name = ing.get("ingredient_name", "").strip()
        if not raw_name:
            continue

        normalized = normalize_ingredient(raw_name)

        if normalized not in ingredients_dict:
            ingredients_dict[normalized] = {
                "ingredient_id": f"I_{uuid.uuid4().hex[:8]}",
                "normalized_name": normalized,
                "raw_name_example": raw_name,
                "ingredient_url": ing.get("ingredient_url", ""),
                "source": SOURCE_NAME
            }

        product_ingredient_rows.append([
            product_id,
            ingredients_dict[normalized]["ingredient_id"]
        ])

# =========================
# SAVE FILES
# =========================

# Products
pd.DataFrame(
    products_rows,
    columns=[
        "product_id",
        "product_name",
        "brand",
        "category",
        "source",
        "product_url",
        "image_url"
    ]
).to_csv(OUT_DIR + "products.csv", index=False)

# Ingredients
pd.DataFrame(
    ingredients_dict.values()
).to_csv(OUT_DIR + "ingredients.csv", index=False)

# Product ↔ Ingredient mapping
pd.DataFrame(
    product_ingredient_rows,
    columns=["product_id", "ingredient_id"]
).to_csv(OUT_DIR + "product_ingredient_map.csv", index=False)

print("✅ Incidecoder knowledge base created successfully")
print(f"📦 Products: {len(products_rows)}")
print(f"🧪 Ingredients: {len(ingredients_dict)}")
