# services/reverse_bid.py

def evaluate_bid(product_price, bid):
    """
    Hidden-threshold reverse bidding:
      - floor = product_price * 0.80  (assume cost ~80% of list price)
      - min_margin = 50
      - accept if bid >= floor + min_margin
    """
    floor = round(product_price * 0.80)
    min_margin = 50
    accepted = bid >= (floor + min_margin)
    final_price = bid if accepted else None
    return {
        "accepted": accepted,
        "threshold_hint": floor + min_margin,  # for debugging/demo
        "final_price": final_price
    }