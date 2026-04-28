import requests
from bs4 import BeautifulSoup
import os
import json
import pandas as pd
import time
from urllib.parse import urljoin

# ==============================
# CONFIG
# ==============================
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
}

BASE_URL = "https://incidecoder.com"
OUTPUT_DIR = "output"
IMAGE_DIR = "images"

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(IMAGE_DIR, exist_ok=True)

# ==============================
# LOAD PRODUCT URLS
# ==============================
urls_df = pd.read_csv("output/product_urls.csv")
PRODUCT_URLS = urls_df["product_url"].dropna().unique().tolist()

print(f"✅ Loaded {len(PRODUCT_URLS)} product URLs")

# ==============================
# SCRAPE PRODUCT
# ==============================
def scrape_product(url):
    print(f"Scraping: {url}")

    r = requests.get(url, headers=HEADERS, timeout=30)
    soup = BeautifulSoup(r.text, "html.parser")

    # ---------- Product Name ----------
    h1 = soup.find("h1")
    product_name = h1.get_text(strip=True) if h1 else None

    # ---------- Image ----------
    image_url = None
    pic = soup.find("picture")
    if pic:
        img = pic.find("img")
        if img and img.get("src"):
            image_url = img["src"]

    local_image_path = None
    if image_url:
        filename = image_url.split("/")[-1]
        local_image_path = os.path.join(IMAGE_DIR, filename)
        if not os.path.exists(local_image_path):
            img_bytes = requests.get(image_url, headers=HEADERS).content
            with open(local_image_path, "wb") as f:
                f.write(img_bytes)

    # ---------- INGREDIENTS (CORRECT FIX) ----------
    ingredients = []

    ingred_container = soup.find("div", id="ingredlist-short")

    if ingred_container:
        for a in ingred_container.select("a.ingred-link"):
            name = a.get_text(strip=True)
            href = a.get("href")

            if name and href:
                ingredients.append({
                    "ingredient_name": name,
                    "ingredient_url": urljoin(BASE_URL, href)
                })

    # Deduplicate
    ingredients = list({i["ingredient_name"]: i for i in ingredients}.values())

    if not ingredients:
        print(f"⚠️  No ingredients found for: {url}")

    return {
        "product_name": product_name,
        "product_url": url,
        "image_url": image_url,
        "local_image_path": local_image_path,
        "ingredient_count": len(ingredients),
        "ingredients": ingredients
    }

# ==============================
# MAIN
# ==============================
all_products = []

for i, url in enumerate(PRODUCT_URLS, start=1):
    try:
        print(f"[{i}/{len(PRODUCT_URLS)}]")
        product = scrape_product(url)
        all_products.append(product)
        time.sleep(2)
    except Exception as e:
        print(f"❌ Error: {e}")

# ---------- SAVE JSON ----------
with open(f"{OUTPUT_DIR}/products.json", "w", encoding="utf-8") as f:
    json.dump(all_products, f, indent=2, ensure_ascii=False)

# ---------- SAVE CSV (INGREDIENT-LEVEL) ----------
rows = []

for p in all_products:
    for ing in p["ingredients"]:
        rows.append({
            "product_name": p["product_name"],
            "product_url": p["product_url"],
            "image_url": p["image_url"],
            "local_image_path": p["local_image_path"],
            "ingredient_name": ing["ingredient_name"],
            "ingredient_url": ing["ingredient_url"]
        })

df = pd.DataFrame(rows)
df.to_csv(f"{OUTPUT_DIR}/products.csv", index=False)

print("✅ INCIDecoder scraping finished successfully")
print(f"📊 Total ingredient rows: {len(df)}")
