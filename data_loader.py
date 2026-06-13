import sqlite3
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"


def load_requests() -> pd.DataFrame:
    path = DATA_DIR / "requests.csv"

    df = pd.read_csv(path)

    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["closed_at"] = pd.to_datetime(df["closed_at"], errors="coerce")

    df["department"] = df["department"].fillna("Не указано")
    df["request_type"] = df["request_type"].fillna("Не указано")
    df["product_area"] = df["product_area"].fillna("Не указано")
    df["assignee"] = df["assignee"].fillna("Не назначен")
    df["status"] = df["status"].fillna("unknown").astype(str).str.lower()

    df["sla_hours"] = pd.to_numeric(df["sla_hours"], errors="coerce").fillna(0)
    df["actual_hours"] = pd.to_numeric(df["actual_hours"], errors="coerce").fillna(0)
    df["reopened"] = pd.to_numeric(df["reopened"], errors="coerce").fillna(0)
    df["client_score"] = pd.to_numeric(df["client_score"], errors="coerce")

    df["priority"] = df["priority"].fillna("medium").astype(str).str.lower()
    df["text"] = df["text"].fillna("")

    df["sla_breached"] = df["actual_hours"] > df["sla_hours"]

    return df


def load_tasks() -> pd.DataFrame:
    path = DATA_DIR / "tasks.xlsx"

    df = pd.read_excel(path)

    df["due_date"] = pd.to_datetime(df["due_date"], errors="coerce")

    df["assignee"] = df["assignee"].fillna("Не назначен")
    df["status"] = df["status"].fillna("unknown").astype(str).str.lower()
    df["sprint"] = df["sprint"].fillna("unknown").astype(str).str.lower()
    df["priority"] = df["priority"].fillna("medium").astype(str).str.lower()
    df["product_area"] = df["product_area"].fillna("Не указано")
    df["task_type"] = df["task_type"].fillna("Не указано")

    df["estimate_hours"] = pd.to_numeric(df["estimate_hours"], errors="coerce").fillna(0)

    df["blocked"] = (
        df["blocked"]
        .fillna(False)
        .astype(str)
        .str.lower()
        .isin(["true", "1", "yes", "да"])
    )

    df["linked_request_id"] = df["linked_request_id"].fillna("")
    df["skills_required"] = df["skills_required"].fillna("")

    return df


def load_product_metrics() -> pd.DataFrame:
    path = DATA_DIR / "product_metrics.sqlite"

    conn = sqlite3.connect(path)

    df = pd.read_sql_query(
        "SELECT * FROM product_metrics",
        conn
    )

    conn.close()

    df["metric_date"] = pd.to_datetime(df["metric_date"], errors="coerce")

    return df