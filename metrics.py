from datetime import timedelta

import pandas as pd


TEAM_CAPACITY = {
    "Анна": 32,
    "Дмитрий": 32,
    "Мария": 32,
    "Не назначен": 0,
}


TEAM_SKILLS = {
    "Анна": ["reporting", "data_quality", "kyc"],
    "Дмитрий": ["payments", "backend", "incident"],
    "Мария": ["analytics", "dashboards", "docs"],
    "Не назначен": [],
}


def get_week_periods(requests: pd.DataFrame):
    max_date = requests["created_at"].max()

    current_week_start = max_date - timedelta(days=6)
    current_week_end = max_date

    previous_week_start = current_week_start - timedelta(days=7)
    previous_week_end = current_week_start - timedelta(days=1)

    return current_week_start, current_week_end, previous_week_start, previous_week_end


def calculate_request_metrics(requests: pd.DataFrame):
    current_start, current_end, prev_start, prev_end = get_week_periods(requests)

    current = requests[
        (requests["created_at"] >= current_start)
        & (requests["created_at"] <= current_end)
    ].copy()

    previous = requests[
        (requests["created_at"] >= prev_start)
        & (requests["created_at"] <= prev_end)
    ].copy()

    current_count = len(current)
    previous_count = len(previous)

    if previous_count == 0:
        dynamics_percent = 100 if current_count > 0 else 0
    else:
        dynamics_percent = round(
            (current_count - previous_count) / previous_count * 100,
            1
        )

    if current_count > 0:
        sla_breach_share = round(current["sla_breached"].mean() * 100, 1)
        avg_resolution_hours = round(current["actual_hours"].mean(), 1)
        reopened_count = int(current["reopened"].sum())
        avg_client_score = round(current["client_score"].mean(), 2)
    else:
        sla_breach_share = 0
        avg_resolution_hours = 0
        reopened_count = 0
        avg_client_score = 0

    metrics = {
        "current_week_start": current_start.date(),
        "current_week_end": current_end.date(),
        "previous_week_start": prev_start.date(),
        "previous_week_end": prev_end.date(),
        "requests_count": current_count,
        "previous_requests_count": previous_count,
        "dynamics_percent": dynamics_percent,
        "top_departments": current["department"].value_counts().head(5).to_dict(),
        "top_request_types": current["request_type"].value_counts().head(5).to_dict(),
        "sla_breach_share": sla_breach_share,
        "avg_resolution_hours": avg_resolution_hours,
        "reopened_count": reopened_count,
        "avg_client_score": avg_client_score,
        "problem_product_areas": (
            current.groupby("product_area")["sla_breached"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
            .to_dict()
        ),
    }

    return metrics, current, previous


def calculate_task_metrics(tasks: pd.DataFrame, current_week_end):
    current_sprint = tasks[tasks["sprint"] == "current"].copy()

    overdue = current_sprint[
        (current_sprint["due_date"].dt.date < current_week_end)
        & (~current_sprint["status"].isin(["done", "closed"]))
    ].copy()

    blocked = current_sprint[current_sprint["blocked"] == True].copy()

    unassigned = current_sprint[current_sprint["assignee"] == "Не назначен"].copy()

    linked = current_sprint[current_sprint["linked_request_id"] != ""].copy()

    workload = (
        current_sprint
        .groupby("assignee")["estimate_hours"]
        .sum()
        .reset_index()
        .rename(columns={"estimate_hours": "planned_hours"})
    )

    workload["capacity"] = workload["assignee"].map(TEAM_CAPACITY).fillna(32)
    workload["load_percent"] = workload.apply(
        lambda row: round(row["planned_hours"] / row["capacity"] * 100, 1)
        if row["capacity"] else 0,
        axis=1
    )
    workload["over_capacity"] = workload["load_percent"] > 100

    metrics = {
        "current_sprint_tasks_count": len(current_sprint),
        "overdue_tasks_count": len(overdue),
        "blocked_tasks_count": len(blocked),
        "unassigned_tasks_count": len(unassigned),
        "linked_tasks_count": len(linked),
        "task_type_distribution": current_sprint["task_type"].value_counts().to_dict(),
        "workload": workload.to_dict(orient="records"),
        "overdue_tasks": overdue.to_dict(orient="records"),
        "blocked_tasks": blocked.to_dict(orient="records"),
        "unassigned_tasks": unassigned.to_dict(orient="records"),
    }

    return metrics


def calculate_team_metrics(requests_current: pd.DataFrame, tasks: pd.DataFrame):
    current_sprint = tasks[tasks["sprint"] == "current"].copy()

    task_counts = current_sprint.groupby("assignee")["task_id"].count()
    task_hours = current_sprint.groupby("assignee")["estimate_hours"].sum()
    request_counts = requests_current.groupby("assignee")["request_id"].count()

    people = sorted(set(list(task_counts.index) + list(request_counts.index)))

    result = []

    for person in people:
        capacity = TEAM_CAPACITY.get(person, 32)
        hours = float(task_hours.get(person, 0))
        load_percent = round(hours / capacity * 100, 1) if capacity else 0

        result.append({
            "person": person,
            "capacity": capacity,
            "task_count": int(task_counts.get(person, 0)),
            "request_count": int(request_counts.get(person, 0)),
            "total_estimate_hours": hours,
            "load_percent": load_percent,
            "over_capacity": load_percent > 100,
            "skills": ", ".join(TEAM_SKILLS.get(person, [])),
        })

    return result


def calculate_product_summary(product_metrics: pd.DataFrame):
    result = []

    for _, row in product_metrics.iterrows():
        result.append({
            "metric_date": row["metric_date"].date(),
            "product_area": row["product_area"],
            "availability": row["availability"],
            "incidents_count": int(row["incidents_count"]),
            "business_weight": int(row["business_weight"]),
            "criticality": int(row["criticality"]),
        })

    return result