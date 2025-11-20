from typing import List, Dict, Optional
from db import get_conn

def update_price_preference(user_id: int, category: str, price: float) -> bool:
    """Update price preference for a category based on a purchase"""
    conn = get_conn()
    cur = conn.cursor()
    try:
        # Get current preferences
        cur.execute("""
            SELECT min_comfort, max_comfort, avg_spend 
            FROM price_preferences 
            WHERE user_id = ? AND category = ?
        """, (user_id, category))
        prefs = cur.fetchone()
        
        if prefs:
            # Update existing preferences
            min_comfort = min(prefs['min_comfort'], price)
            max_comfort = max(prefs['max_comfort'], price)
            # Update average with new price (simple average)
            avg_spend = (prefs['avg_spend'] + price) / 2
        else:
            # Create new preferences
            min_comfort = price
            max_comfort = price
            avg_spend = price

        # Update or insert preferences
        cur.execute("""
            INSERT INTO price_preferences 
            (user_id, category, min_comfort, max_comfort, avg_spend, last_purchase_price)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, category) DO UPDATE SET
                min_comfort = excluded.min_comfort,
                max_comfort = excluded.max_comfort,
                avg_spend = excluded.avg_spend,
                last_purchase_price = excluded.last_purchase_price,
                updated_at = CURRENT_TIMESTAMP
        """, (user_id, category, min_comfort, max_comfort, avg_spend, price))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error updating price preference: {e}")
        return False
    finally:
        conn.close()

def personalized_category_sort(products: List[Dict], user_id: int, category: str) -> List[Dict]:
    """Sort products in a category based on user's price preferences.

    Ordering rules implemented to match user's request:
    - Determine a reference price (ref): prefer `last_purchase_price` from
      `price_preferences` if present and > 0, otherwise use `max_price` from
      `budget_ranges` if set, otherwise fall back to `avg_spend` or None.
    - If ref is None: return products sorted by price ascending.
    - Otherwise compute a pivot price:
        * If some product price == ref, pivot = ref
        * Else pivot = smallest product price > ref (next higher)
        * If no product > ref, pivot = max product price (highest)
    - Final ordering: all products with price >= pivot in ascending order
      (starting at pivot), then all products with price < pivot in descending order.

    This yields sequences like the examples in the issue report.
    """

    # fetch preferences and budget (if any)
    conn = get_conn()
    cur = conn.cursor()
    prefs = None
    budget_row = None
    try:
        cur.execute("""
            SELECT min_comfort, max_comfort, avg_spend, last_purchase_price
            FROM price_preferences
            WHERE user_id = ? AND category = ?
        """, (user_id, category))
        prefs = cur.fetchone()

        # also try to read explicit budget range (budget_ranges.max_price)
        cur.execute("""
            SELECT max_price FROM budget_ranges WHERE user_id = ? AND category = ?
        """, (user_id, category))
        budget_row = cur.fetchone()
    finally:
        conn.close()

    # convert sqlite3.Row to plain dicts so .get works consistently
    if prefs:
        try:
            prefs = dict(prefs)
        except Exception:
            # leave as-is if conversion fails
            pass
    if budget_row:
        try:
            budget_row = dict(budget_row)
        except Exception:
            pass

    # helper to read keys from sqlite3.Row or dict
    def row_get(row, key):
        try:
            return row[key]
        except Exception:
            try:
                return row.get(key)
            except Exception:
                return None

    # determine reference price
    ref: Optional[float] = None
    if prefs:
        lp_raw = row_get(prefs, 'last_purchase_price')
        if lp_raw is not None:
            try:
                lp = float(lp_raw)
                if lp > 0:
                    ref = lp
            except Exception:
                ref = None

    if ref is None and budget_row:
        mp = row_get(budget_row, 'max_price')
        if mp is not None:
            try:
                ref = float(mp)
            except Exception:
                ref = None

    if ref is None and prefs:
        av = row_get(prefs, 'avg_spend')
        if av is not None:
            try:
                ref = float(av)
            except Exception:
                ref = None

    # if no reference, fallback to simple ascending sort
    try:
        price_vals = [float(p['price']) for p in products]
    except Exception:
        # if any parsing fails, fallback to original list
        return products

    if ref is None:
        return sorted(products, key=lambda p: float(p['price']))

    # unique sorted price points
    unique_prices = sorted(sorted(set(price_vals)))

    # find pivot price
    pivot = None
    # exact match
    for pv in unique_prices:
        if abs(pv - ref) < 1e-6:
            pivot = pv
            break

    # next higher
    if pivot is None:
        higher = [pv for pv in unique_prices if pv > ref]
        if higher:
            pivot = min(higher)
        else:
            # no higher price; start from the highest available
            pivot = max(unique_prices)

    # build ordered price buckets: >= pivot ascending, < pivot descending
    prices_above = [pv for pv in unique_prices if pv >= pivot]
    prices_above.sort()
    prices_below = [pv for pv in unique_prices if pv < pivot]
    prices_below.sort(reverse=True)

    ordered = []
    # helper: add products with a given price preserving original input order
    def add_by_price(val: float):
        for prod in products:
            try:
                if float(prod.get('price', 0)) == val:
                    ordered.append(prod)
            except Exception:
                continue

    for pv in prices_above:
        add_by_price(pv)
    for pv in prices_below:
        add_by_price(pv)

    # add comfort indicators if prefs available
    if prefs:
        for p in ordered:
            try:
                pr = float(p['price'])
                minc = row_get(prefs, 'min_comfort')
                maxc = row_get(prefs, 'max_comfort')
                try:
                    minc = float(minc) if minc is not None else None
                except Exception:
                    minc = None
                try:
                    maxc = float(maxc) if maxc is not None else None
                except Exception:
                    maxc = None

                if minc is not None and pr <= minc:
                    p['comfort_range'] = 'below'
                elif maxc is not None and pr <= maxc:
                    p['comfort_range'] = 'within'
                else:
                    p['comfort_range'] = 'above'
            except Exception:
                p['comfort_range'] = 'unknown'

    return ordered
