# scripts/seed_data.py
import json
from pathlib import Path

categories = [
    "shoes", "mobile", "laptop", "Tshirt", "tv",
    "watch", "yoga mat", "lunch box", "blazer", "jacket"
]

def build_products():
    products = []
    pid = 1
    for cat in categories:
        for i in range(1, 11):
            if cat == "mobile":
                price = 5000 + i * 1000
            elif cat == "laptop":
                price = 25000 + i * 3000
            elif cat == "tv":
                price = 12000 + i * 2000
            else:
                price = 300 + i * 200
            products.append({
                "id": pid,
                "name": f"{cat.capitalize()} Model {i}",
                "category": cat,
                "price": price,
                "brand": f"Brand {i}",
                "image": f"/static/images/{cat}/{cat}{i}.png",
                "specs": {"rating": round(3.6 + (i * 0.1), 1)}
            })
            pid += 1
    return products

if __name__ == "__main__":
    out_dir = Path("data")
    out_dir.mkdir(exist_ok=True)
    with open(out_dir / "products.json", "w") as f:
        json.dump(build_products(), f, indent=2)
    print("data/products.json generated.")