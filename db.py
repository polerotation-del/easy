# db.py
import sqlite3
from pathlib import Path

DB_PATH = Path("easyship.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()

    # users
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      username TEXT UNIQUE NOT NULL,
      email TEXT,
      password TEXT NOT NULL
    );
    """)

    # budget ranges per category
    cur.execute("""
    CREATE TABLE IF NOT EXISTS budget_ranges(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      category TEXT NOT NULL,
      min_price REAL NOT NULL,
      max_price REAL NOT NULL,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      UNIQUE(user_id, category)
    );
    """)

    # purchase history to track spending patterns
    cur.execute("""
    CREATE TABLE IF NOT EXISTS purchase_history(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      category TEXT NOT NULL,
      product_id INTEGER NOT NULL,
      price_paid REAL NOT NULL,
      purchased_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # price preferences per category (system calculated)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS price_preferences(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      category TEXT NOT NULL,
      min_comfort REAL NOT NULL,
      max_comfort REAL NOT NULL,
      avg_spend REAL NOT NULL,
      last_purchase_price REAL NOT NULL,
      confidence_score REAL DEFAULT 0.5,
      updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      UNIQUE(user_id, category)
    );
    """)

    # cart items
    cur.execute("""
    CREATE TABLE IF NOT EXISTS cart(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      product_id INTEGER NOT NULL,
      qty INTEGER NOT NULL,
      price REAL NOT NULL
    );
    """)

    conn.commit()
    conn.close()