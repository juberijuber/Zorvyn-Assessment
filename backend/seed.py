"""
seed.py — Populates the database with demo users and financial records.

Usage:
    cd backend
    python seed.py

Demo accounts created:
    admin@finance.dev   / admin123   (role: admin)
    analyst@finance.dev / analyst123 (role: analyst)
    viewer@finance.dev  / viewer123  (role: viewer)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import init_db, execute, fetch_one
from app.services.auth_service import hash_password
from datetime import date, timedelta
import random

USERS = [
    {"name": "Admin User",    "email": "admin@finance.dev",   "password": "admin123",   "role": "admin"},
    {"name": "Alice Analyst", "email": "analyst@finance.dev", "password": "analyst123", "role": "analyst"},
    {"name": "Victor Viewer", "email": "viewer@finance.dev",  "password": "viewer123",  "role": "viewer"},
]

CATEGORIES = {
    "income":  ["Salary", "Freelance", "Investment Returns", "Bonus", "Rental Income"],
    "expense": ["Rent", "Utilities", "Groceries", "Transport", "Marketing", "Software", "Salaries Paid", "Miscellaneous"],
}

NOTES_POOL = [
    "Q1 payment", "Monthly recurring", "One-time charge", "Quarterly review",
    "Approved by finance team", None, None, None,
]

def seed_users() -> dict:
    """Insert demo users, return map of email → id."""
    id_map = {}
    for u in USERS:
        existing = fetch_one("SELECT id FROM users WHERE email = %s", (u["email"],))
        if existing:
            print(f"  ✓ User already exists: {u['email']}")
            id_map[u["email"]] = existing["id"]
            continue
        row = execute(
            """
            INSERT INTO users (name, email, password, role)
            VALUES (%s, %s, %s, %s) RETURNING id
            """,
            (u["name"], u["email"], hash_password(u["password"]), u["role"]),
            returning=True,
        )
        id_map[u["email"]] = row["id"]
        print(f"  + Created user: {u['email']} ({u['role']})")
    return id_map


def seed_records(user_id_map: dict):
    """Insert ~30 sample financial records spread across the past 12 months."""
    analyst_id = user_id_map.get("analyst@finance.dev")
    admin_id   = user_id_map.get("admin@finance.dev")
    creators   = [analyst_id, admin_id]

    today = date.today()
    records_added = 0

    for i in range(30):
        record_type = random.choice(["income", "expense"])
        category    = random.choice(CATEGORIES[record_type])
        amount      = round(random.uniform(500, 15000), 2)
        record_date = today - timedelta(days=random.randint(0, 365))
        notes       = random.choice(NOTES_POOL)
        created_by  = random.choice(creators)

        execute(
            """
            INSERT INTO financial_records (created_by, amount, type, category, date, notes)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (created_by, amount, record_type, category, record_date, notes),
        )
        records_added += 1

    print(f"  + Inserted {records_added} financial records")


if __name__ == "__main__":
    print("\n🌱 Seeding Finance Dashboard Database...\n")
    init_db()
    user_ids = seed_users()
    seed_records(user_ids)
    print("\n✅ Seed complete!\n")
    print("Demo accounts:")
    for u in USERS:
        print(f"  {u['role']:10} → {u['email']}  /  {u['password']}")
    print()
