import requests
from bs4 import BeautifulSoup
import csv
import time
import random
import os

BASE_URL = "https://incidecoder.com"
INGREDIENT_LIST_URL = "https://incidecoder.com/ingredients"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

OUTPUT_FILE = "output/ingredient_urls.csv"
os.makedirs("output", exist_ok=True)

session = requests.Session()
session.headers.update(HEADERS)

# ==============================
# LOAD EXISTING INGREDIENTS
# ==============================
ingredient_urls = set()

if os.path.exists(OUTPUT_FILE):
    with open(OUTPUT_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            ingredient_urls.add(row[0])

print(f"🔁 Resumed with {len(ingredient_urls)} existing ingredients")

# ==============================
# SCRAPING LOOP
# ==============================
page = 1
MAX_EMPTY_PAGES = 3   # stop after 3 pages with no new ingredients
empty_pages = 0

while True:
    print(f"\nScraping ingredient page {page}")
    url = f"{INGREDIENT_LIST_URL}?page={page}"

    r = session.get(url, timeout=30)
    if r.status_code != 200:
        print("❌ Request failed — stopping")
        break

    soup = BeautifulSoup(r.text, "html.parser")
    links = soup.select('a[href^="/ingredients/"]')

    if not links:
        print("✅ No ingredient links found — stopping")
        break

    new_count = 0

    with open(OUTPUT_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        # write header only once
        if os.stat(OUTPUT_FILE).st_size == 0:
            writer.writerow(["ingredient_url"])

        for a in links:
            full_url = BASE_URL + a["href"]

            if full_url not in ingredient_urls:
                ingredient_urls.add(full_url)
                writer.writerow([full_url])
                new_count += 1

    print(f"➕ New ingredients on page {page}: {new_count}")

    if new_count == 0:
        empty_pages += 1
        if empty_pages >= MAX_EMPTY_PAGES:
            print("🛑 No new ingredients found for multiple pages — stopping")
            break
    else:
        empty_pages = 0

    page += 1000
    time.sleep(random.uniform(2.5, 4.5))

print(f"\n✅ TOTAL INGREDIENTS SAVED: {len(ingredient_urls)}")
