import requests
from bs4 import BeautifulSoup
import time
import pandas as pd

BASE_URL = "https://incidecoder.com"
LISTING_URL = "https://incidecoder.com/products"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def get_product_links(page_url):
    response = requests.get(page_url, headers=HEADERS, timeout=20)
    soup = BeautifulSoup(response.text, "html.parser")

    product_links = set()

    for a in soup.select('a[href^="/products/"]'):
        href = a.get("href")
        if href and not href.endswith("/products"):
            product_links.add(BASE_URL + href)

    return product_links


if __name__ == "__main__":

    all_products = set()
    page = 1

    while True:
        url = f"{LISTING_URL}?page={page}"
        print(f"Scraping listing page {page}")

        links = get_product_links(url)

        if not links:
            print("No more products found. Stopping.")
            break

        before_count = len(all_products)
        all_products.update(links)
        after_count = len(all_products)

        if after_count == before_count:
            print("No new products added. Stopping.")
            break

        page += 1
        time.sleep(2)  # polite delay

    df = pd.DataFrame(sorted(all_products), columns=["product_url"])
    df.to_csv("output/product_urls.csv", index=False)

    print(f"✅ Total products found: {len(all_products)}")
