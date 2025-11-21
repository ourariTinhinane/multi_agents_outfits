import requests
import time
import json
from dotenv import load_dotenv
import os

# Charger les variables d'environnement depuis .env
load_dotenv()

APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")
ACTOR_ID = os.getenv("ACTOR_ID")
BASE_URL = os.getenv("BASE_URL", "https://www.zalando.co.uk")  # Valeur par défaut si non définie

START_ACTOR_URL = f"https://api.apify.com/v2/acts/{ACTOR_ID}/runs?token={APIFY_API_TOKEN}"

def build_payload(category_path, limit=50):
    """Construit dynamiquement le payload pour l'Actor"""
    full_url = f"{BASE_URL}/{category_path.strip('/')}/"
    return {
        "maxConcurrency": 4,
        "maxRequestRetries": 3,
        "startUrls": [full_url],
        "limit": limit
    }

def start_actor(payload):
    resp = requests.post(START_ACTOR_URL, json=payload)
    resp.raise_for_status()
    run_data = resp.json()["data"]
    run_id = run_data["id"]
    dataset_id = run_data["defaultDatasetId"]
    print(f"Actor started. Run ID: {run_id}, Dataset ID: {dataset_id}")
    return run_id, dataset_id

def wait_for_run_completion(run_id):
    status_url = f"https://api.apify.com/v2/acts/{ACTOR_ID}/runs/{run_id}?token={APIFY_API_TOKEN}"
    while True:
        resp = requests.get(status_url)
        resp.raise_for_status()
        status = resp.json()["data"]["status"]
        print(f"Current run status: {status}")
        if status in ["SUCCEEDED", "FAILED", "ABORTED"]:
            return status
        time.sleep(5)

def get_actor_results(dataset_id):
    url = f"https://api.apify.com/v2/datasets/{dataset_id}/items?token={APIFY_API_TOKEN}&format=json"
    resp = requests.get(url)
    resp.raise_for_status()
    products = resp.json()
    print(f"Fetched {len(products)} products.\n")
    return products

def format_products(products):
    structured = []
    for p in products:
        structured.append({
            "name": p.get("name", "No name"),
            "brand": p.get("brand", "No brand"),
            "imageUrl": p.get("imageUrl", "No image"),
            "currencySymbol": p.get("currencySymbol", "£"),
            "originalPrice": p.get("originalPrice", "No price"),
            "promotionalPrice": p.get("promotionalPrice"),
            "discountPercent": p.get("discountPercent"),
            "sku": p.get("sku", "No SKU"),
            "productUrl": p.get("productUrl", "No URL")
        })
    return structured

def main():
    category = input("Saisis la catégorie Zalando (ex: womens-clothing/dresses): ").strip()
    limit = input("Combien de produits veux-tu récupérer ? (ex: 50): ").strip()
    limit = int(limit) if limit.isdigit() else 50

    payload = build_payload(category, limit)
    run_id, dataset_id = start_actor(payload)
    status = wait_for_run_completion(run_id)
    
    if status != "SUCCEEDED":
        print(f"Actor run ended with status: {status}")
        return
    
    products = get_actor_results(dataset_id)
    structured_products = format_products(products)
    
    print(json.dumps(structured_products, indent=4))

if __name__ == "__main__":
    main()
    #jjjjj
