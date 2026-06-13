import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

db_path = DATA_DIR / "product_metrics.sqlite"

conn = sqlite3.connect(db_path)

conn.execute("""
CREATE TABLE IF NOT EXISTS product_metrics (
    metric_date TEXT,
    product_area TEXT,
    availability REAL,
    incidents_count INTEGER,
    business_weight INTEGER,
    criticality INTEGER
)
""")

conn.execute("DELETE FROM product_metrics")

rows = [
    ("2026-06-09", "Отчетность", 99.1, 2, 8, 7),
    ("2026-06-10", "Платежи", 97.5, 5, 10, 10),
    ("2026-06-11", "KYC", 98.4, 3, 9, 8),
    ("2026-06-12", "Дашборды", 99.8, 1, 5, 4),
]

conn.executemany("""
INSERT INTO product_metrics (
    metric_date,
    product_area,
    availability,
    incidents_count,
    business_weight,
    criticality
)
VALUES (?, ?, ?, ?, ?, ?)
""", rows)

conn.commit()
conn.close()

print("SQLite database created:", db_path)