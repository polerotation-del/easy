# services/personalization.py

def personalized_sort(products, user_budget, user_price_pref):
    """
    Enhanced sorting of products based on:
    1) Budget status (primary factor):
       - Products within budget get highest priority
       - Products slightly above budget (within 10%) get second priority
       - Rest are sorted by price
    2) Price preference history:
       - Products near last purchase price get boosted
    3) Value rating:
       - Calculate value rating based on features/price ratio
    """
    budget = user_budget  # float or None
    last_price = user_price_pref  # float or None

    def score(p):
        base = 0
        try:
            price = float(p["price"])
        except (ValueError, TypeError):
            return 0  # Invalid price gets lowest score
        
        if price <= 0:
            return 0  # Zero/negative prices get lowest score

        # Primary: Budget-based scoring
        if budget is not None and budget > 0:
            try:
                # Give highest priority to exact budget matches
                if abs(price - budget) < 1:  # Within ₹1 of budget (exact match)
                    base += 5000  # Highest possible score for exact matches
                else:
                    # Calculate how close we are to the budget
                    price_diff_percent = abs((price - budget) / budget) * 100
                    
                    if price_diff_percent <= 5:  # Within 5% of budget
                        base += 4000 - (price_diff_percent * 200)  # 4000-3000 points
                    elif price <= budget:
                        # Under budget but not close - lower priority
                        base += 2000 - (price_diff_percent * 20)  # 2000-0 points
                    elif price <= budget * 1.1:  # Up to 10% over budget
                        base += 1000 - (price_diff_percent * 10)  # 1000-0 points
                    else:
                        # Way over budget - negative score based on how far over
                        base -= price_diff_percent * 10
            except ZeroDivisionError:
                # Fallback scoring if budget calculations fail
                if price <= budget:
                    base += 1000
                else:
                    base -= 1000
        
        # Secondary: Price preference proximity
        if last_price is not None and last_price > 0:
            try:
                price_diff_ratio = abs(price - last_price) / last_price
                preference_score = 500 * (1 - price_diff_ratio)  # Max 500 when price = last_price
                base += max(0, preference_score)  # Don't let it go negative
            except ZeroDivisionError:
                pass  # Skip preference scoring if last_price is 0
        
        # Value rating (basic implementation)
        # This could be enhanced with actual feature analysis
        value_score = 100  # Base value score
        if "rating" in p:
            value_score *= (p["rating"] / 5)  # Adjust by rating if available
        base += value_score
        
        # For products within budget, add a small randomization factor
        # to avoid always showing the same order
        if budget is not None and price <= budget:
            import random
            base += random.uniform(0, 50)  # Small random boost
            
        return -base  # Negative because Python sorts ascending

    # Sort products
    sorted_products = sorted(products, key=score)
    
    # Add budget status indicator to each product
    for p in sorted_products:
        if budget is not None:
            if p["price"] <= budget:
                p["budget_status"] = "within"
            elif p["price"] <= budget * 1.1:
                p["budget_status"] = "close"
            else:
                p["budget_status"] = "over"
        else:
            p["budget_status"] = "no_budget"
            
        # Add potential savings indicator if price is significantly below budget
        if budget is not None and p["price"] < budget:
            p["savings"] = budget - p["price"]
            p["savings_percent"] = ((budget - p["price"]) / budget) * 100
    
    return sorted_products