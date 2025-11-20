# services/mba.py
from collections import defaultdict

# A tiny rule base: category -> related categories (for cross-sell)
RULES = {
    "mobile":   ["earbuds", "mobile case"],
    "laptop":   ["mouse", "keyboard", "backpack"],
    "shoes":    ["socks", "polish"],
    "watch":    ["sunglass", "wallet"],
    "Tshirt":   ["shorts", "pants"],
    "tv":       ["stablizer", "soundbar"],
    "yoga mat": ["doubleTT", "bottle"],
    "lunch box":["bottle", "coffee mug"],
    "blazer":  ["trousers", "tie","shoes"],
    "jacket":   ["sunglass", "Tshirt", "watch"],
    "earbuds": ["mobile"],
    "mouse":   ["laptop", "Keyboard"],
    "socks":   ["shoes"],
    "sunglass":["watch", "jacket"],
    "shorts":  ["Tshirt"],
    "pants":   ["Tshirt", "shorts"],
    "trousers":["blazer","jacket"],
    "coffee mug": ["lunch box"],
    "bottle":    ["lunch box"],
    "tie":       ["blazer"],
    "keyboard":  ["laptop", "mouse"],
    "wallet":    ["watch"],
    "doublett":["yoga mat"]
}

def related_products(all_products, product, k=6):
    """Return up to k products from related categories."""
    rel_cats = RULES.get(product["category"], [])
    cat_group = defaultdict(list)
    for p in all_products:
        cat_group[p["category"]].append(p)
    out = []
    for rc in rel_cats:
        out.extend(cat_group.get(rc, []))
        if len(out) >= k:
            break
    return out[:k]