"""
Budget Control Mode and Price Personalization
"""

from typing import Dict, Optional, Tuple, List
from datetime import datetime, timedelta
import sqlite3
import statistics
from db import get_conn

class BudgetController:
    def __init__(self):
        self.alerts = []
        self.warnings = []
    
    def set_budget_range(self, user_id: int, category: str, 
                        min_price: float, max_price: float) -> bool:
        """Set or update budget range for category"""
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO budget_ranges (user_id, category, min_price, max_price)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id, category) DO UPDATE SET
                    min_price = excluded.min_price,
                    max_price = excluded.max_price,
                    updated_at = CURRENT_TIMESTAMP
            """, (user_id, category, min_price, max_price))
            conn.commit()
            self._update_price_preferences(user_id, category)
            return True
        except Exception as e:
            print(f"Error setting budget range: {e}")
            return False
        finally:
            conn.close()
    
    def get_preferences(self, user_id: int, category: str) -> Optional[Dict]:
        """Get user's price preferences for category"""
        conn = get_conn()
        cur = conn.cursor()
        try:
            # Get current preferences
            cur.execute("""
                SELECT * FROM price_preferences 
                WHERE user_id = ? AND category = ?
            """, (user_id, category))
            prefs = cur.fetchone()
            
            if not prefs:
                # Get budget range if no preferences yet
                cur.execute("""
                    SELECT min_price as min_comfort, max_price as max_comfort 
                    FROM budget_ranges 
                    WHERE user_id = ? AND category = ?
                """, (user_id, category))
                budget = cur.fetchone()
                if budget:
                    return {
                        'min_comfort': budget['min_comfort'],
                        'max_comfort': budget['max_comfort'],
                        'avg_spend': (budget['min_comfort'] + budget['max_comfort']) / 2,
                        'last_purchase_price': 0,
                        'confidence_score': 0.3  # Low confidence with only budget
                    }
                return None
            return dict(prefs)
        except Exception as e:
            print(f"Error getting preferences: {e}")
            return None
        finally:
            conn.close()
    
    def record_purchase(self, user_id: int, category: str, 
                        product_id: int, price: float) -> bool:
        """Record purchase and update preferences"""
        conn = get_conn()
        cur = conn.cursor()
        try:
            # Record purchase
            cur.execute("""
                INSERT INTO purchase_history 
                (user_id, category, product_id, price_paid)
                VALUES (?, ?, ?, ?)
            """, (user_id, category, product_id, price))
            conn.commit()
            # Update preferences
            self._update_price_preferences(user_id, category)
            return True
        except Exception as e:
            print(f"Error recording purchase: {e}")
            return False
        finally:
            conn.close()
    
    def _update_price_preferences(self, user_id: int, category: str) -> bool:
        """Update price preferences based on history and budget"""
        conn = get_conn()
        cur = conn.cursor()
        try:
            # Get recent purchase history
            cur.execute("""
                SELECT price_paid 
                FROM purchase_history 
                WHERE user_id = ? AND category = ?
                AND purchased_at >= datetime('now', '-6 months')
                ORDER BY purchased_at DESC
            """, (user_id, category))
            purchases = [row['price_paid'] for row in cur.fetchall()]

            # Get budget range if set
            cur.execute("""
                SELECT min_price, max_price 
                FROM budget_ranges 
                WHERE user_id = ? AND category = ?
            """, (user_id, category))
            budget = cur.fetchone()

            if not purchases and not budget:
                return False

            # Calculate preferences
            if purchases:
                avg_spend = statistics.mean(purchases)
                last_price = purchases[0]
                min_comfort = min(purchases)
                max_comfort = max(purchases)
                # Confidence increases with more purchases
                confidence = min(0.9, 0.3 + (len(purchases) * 0.1))
            else:
                avg_spend = (budget['min_price'] + budget['max_price']) / 2
                last_price = 0
                min_comfort = budget['min_price']
                max_comfort = budget['max_price']
                confidence = 0.3  # Lower confidence with only budget

            # Blend preferences if both exist
            if purchases and budget:
                min_comfort = (min_comfort + budget['min_price']) / 2
                max_comfort = (max_comfort + budget['max_price']) / 2

            # Update preferences
            cur.execute("""
                INSERT INTO price_preferences 
                (user_id, category, min_comfort, max_comfort, avg_spend,
                 last_purchase_price, confidence_score)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id, category) DO UPDATE SET
                    min_comfort = excluded.min_comfort,
                    max_comfort = excluded.max_comfort,
                    avg_spend = excluded.avg_spend,
                    last_purchase_price = excluded.last_purchase_price,
                    confidence_score = excluded.confidence_score,
                    updated_at = CURRENT_TIMESTAMP
            """, (user_id, category, min_comfort, max_comfort, avg_spend,
                  last_price, confidence))
            conn.commit()
            return True

        except Exception as e:
            print(f"Error updating preferences: {e}")
            return False
        finally:
            conn.close()
    
    def get_spending_analysis(self, user_id: int, category: str) -> Optional[Dict]:
        """Get spending analysis for category"""
        conn = get_conn()
        cur = conn.cursor()
        try:
            # Get spending history for last 6 months
            cur.execute("""
                SELECT strftime('%Y-%m', purchased_at) as month,
                       COUNT(*) as num_purchases,
                       SUM(price_paid) as total_spent,
                       AVG(price_paid) as avg_price,
                       MIN(price_paid) as min_price,
                       MAX(price_paid) as max_price
                FROM purchase_history
                WHERE user_id = ? 
                AND category = ?
                AND purchased_at >= datetime('now', '-6 months')
                GROUP BY strftime('%Y-%m', purchased_at)
                ORDER BY month DESC
            """, (user_id, category))
            months = [dict(row) for row in cur.fetchall()]
            
            if not months:
                return None

            # Calculate trends and summary
            total_spent = sum(m['total_spent'] for m in months)
            total_purchases = sum(m['num_purchases'] for m in months)
            avg_monthly_spend = total_spent / len(months)
            avg_purchase_price = total_spent / total_purchases
            
            # Get latest preferences
            prefs = self.get_preferences(user_id, category)
            
            return {
                'monthly_data': months,
                'summary': {
                    'total_spent_6m': total_spent,
                    'total_purchases_6m': total_purchases,
                    'avg_monthly_spend': avg_monthly_spend,
                    'avg_purchase_price': avg_purchase_price,
                    'current_preferences': prefs
                }
            }
            
        except Exception as e:
            print(f"Error getting spending analysis: {e}")
            return None
        finally:
            conn.close()

    def sort_by_preference(self, products: List[Dict], user_id: int, 
                          category: str) -> List[Dict]:
        """Sort products based on user's price preferences"""
        prefs = self.get_preferences(user_id, category)
        if not prefs:
            return products

        def score_product(product):
            price = float(product['price'])
            min_p = prefs['min_comfort']
            max_p = prefs['max_comfort']
            avg_p = prefs['avg_spend']
            
            # Perfect match (0.8-1.0 score)
            if min_p <= price <= max_p:
                distance = abs(price - avg_p) / (max_p - min_p)
                return 1.0 - (distance * 0.2)
                
            # Outside range but close (0.2-0.8 score)
            if price < min_p:
                distance = (min_p - price) / min_p
                return 0.8 - (distance * 0.6)
                
            # Above max price (0.2-0.8 score)
            distance = (price - max_p) / max_p
            return 0.8 - (distance * 0.6)

        return sorted(products, key=score_product, reverse=True)
        
        # Check if purchase would exceed budget
        if spent + amount > budget:
            remaining = budget - spent
            return False, f"Purchase exceeds budget. Only ₹{remaining:.2f} remaining in {category} budget"
        
        # Warn if purchase would use most of remaining budget
        remaining = budget - spent
        if amount > remaining * 0.8:
            self.warnings.append(f"This purchase will use most of your remaining {category} budget")
            
        return True, "Purchase allowed"
    
    def suggest_alternatives(self, user_id: int, category: str, 
                           current_price: float) -> Optional[Dict]:
        """Suggest alternative products within budget"""
        conn = get_conn()
        cur = conn.cursor()
        
        # Get remaining budget
        status = self.get_budget_status(user_id)
        if category not in status:
            conn.close()
            return None
            
        remaining = status[category]['remaining']
        
        # Find products in same category within budget
        cur.execute("""
            SELECT id, name, price
            FROM products 
            WHERE category = ?
            AND price <= ?
            ORDER BY price DESC
            LIMIT 3
        """, (category, remaining))
        
        alternatives = [dict(row) for row in cur.fetchall()]
        conn.close()
        
        if alternatives:
            return {
                'message': f"Found {len(alternatives)} products within your remaining budget of ₹{remaining:.2f}",
                'products': alternatives
            }
        
        return None
    
    def get_budget_alerts(self) -> list:
        """Get any accumulated budget alerts"""
        alerts = self.alerts.copy()
        self.alerts = []  # Clear after reading
        return alerts
    
    def get_budget_warnings(self) -> list:
        """Get any accumulated budget warnings"""
        warnings = self.warnings.copy()
        self.warnings = []  # Clear after reading
        return warnings