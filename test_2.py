import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import os

# ==============================
# CONFIG
# ==============================
INPUT_FILE = "output/ingredient_urls.csv"
OUTPUT_CSV = "output/ingredients_full.csv"
OUTPUT_EXCEL = "output/ingredients_full.xlsx"

MAX_INGREDIENTS = None   # set number like 1000, or None for all
SLEEP_MIN = 2.5
SLEEP_MAX = 5.0
MAX_RETRIES = 5

BASE_URL = "https://incidecoder.com"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

os.makedirs("output", exist_ok=True)

session = requests.Session()
session.headers.update(HEADERS)

# ==============================
# LOAD INGREDIENT URLS
# ==============================
df_urls = pd.read_csv(INPUT_FILE)
ingredient_urls = df_urls["ingredient_url"].tolist()

if MAX_INGREDIENTS:
    ingredient_urls = ingredient_urls[:MAX_INGREDIENTS]

results = []

# ==============================
# SCRAPE INGREDIENT DETAILS
# ==============================
for idx, url in enumerate(ingredient_urls, start=1):
    print(f"[{idx}/{len(ingredient_urls)}] Scraping {url}")

    for attempt in range(MAX_RETRIES):
        try:
            r = session.get(url, timeout=30)
            if r.status_code != 200:
                raise Exception(f"Status {r.status_code}")

            soup = BeautifulSoup(r.text, "html.parser")

            # ------------------------------
            # Ingredient Name
            # ------------------------------
            name_tag = soup.find("h1")
            ingredient_name = name_tag.get_text(strip=True) if name_tag else None

            # ------------------------------
            # AKA / Synonyms
            # ------------------------------
            aka = []
            aka_section = soup.select("div.aka-section a")
            for a in aka_section:
                aka.append(a.get_text(strip=True))

            # ------------------------------
            # Rating (Superstar / Goodie etc.)
            # ------------------------------
            rating = None
            rating_tag = soup.select_one(".ingred-rating")
            if rating_tag:
                rating = rating_tag.get_text(strip=True)

            # ------------------------------
            # Description
            # ------------------------------
            description = None
            desc_tag = soup.select_one("div.ingred-desc")
            if desc_tag:
                description = desc_tag.get_text(" ", strip=True)

            # ------------------------------
            # Functions (Humectant, Emollient, etc.)
            # ------------------------------
            functions = []
            for li in soup.select("div.ingred-functions li"):
                functions.append(li.get_text(strip=True))

            # ------------------------------
            # Comedogenicity / Irritation
            # ------------------------------
            comedogenicity = None
            irritation = None

            for row in soup.select(".ingred-facts-row"):
                text = row.get_text(" ", strip=True).lower()
                if "comedogenic" in text:
                    comedogenicity = row.get_text(" ", strip=True)
                if "irritation" in text:
                    irritation = row.get_text(" ", strip=True)

            results.append({
                "ingredient_name": ingredient_name,
                "ingredient_url": url,
                "aka_names": ", ".join(aka) if aka else None,
                "rating": rating,
                "functions": ", ".join(functions) if functions else None,
                "comedogenicity": comedogenicity,
                "irritation": irritation,
                "description": description
            })

            break

        except Exception as e:
            wait = random.uniform(3, 7)
            print(f"⚠️ Retry {attempt+1}/{MAX_RETRIES} — sleeping {wait:.1f}s")
            time.sleep(wait)

    time.sleep(random.uniform(SLEEP_MIN, SLEEP_MAX))

# ==============================
# SAVE FILES
# ==============================
df = pd.DataFrame(results)

df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")
df.to_excel(OUTPUT_EXCEL, index=False)

print("✅ INGREDIENT SCRAPING COMPLETE")
print(f"CSV saved to: {OUTPUT_CSV}")
print(f"Excel saved to: {OUTPUT_EXCEL}")
