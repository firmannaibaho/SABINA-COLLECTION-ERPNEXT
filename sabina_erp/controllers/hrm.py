"""
HRM & Workforce Scheduling Controller for SABINA ERP.
Manages 3 permanent employees and freelance piecework tailor capacity planning
across low-season (100/mo) and high-season (300-500/week) surges.
"""

from __future__ import annotations

DEFAULT_WEEKLY_CAPACITY_PER_TAILOR = 45  # units/week for standard catalog/seminar bags


def calculate_weekly_tailor_load(
    active_assignments: list[dict],
    tailor_weekly_capacity: int = DEFAULT_WEEKLY_CAPACITY_PER_TAILOR,
) -> dict:
    """
    Aggregate active Work Order assignments per tailor and detect overload
    so Admin/Owner can recruit additional freelance tailors during high season.
    """
    load_by_tailor: dict[str, int] = {}
    for assignment in active_assignments:
        tailor = assignment.get("tailor") or "Unassigned"
        remaining_qty = max(0, int(assignment.get("qty", 0)) - int(assignment.get("produced_qty", 0)))
        load_by_tailor[tailor] = load_by_tailor.get(tailor, 0) + remaining_qty

    overloaded = []
    summary = []
    for tailor, qty in sorted(load_by_tailor.items()):
        utilization_pct = round((qty / tailor_weekly_capacity) * 100, 1) if tailor_weekly_capacity > 0 else 0.0
        status = "OVERLOADED" if qty > tailor_weekly_capacity else "NORMAL"
        entry = {
            "tailor": tailor,
            "remaining_units": qty,
            "weekly_capacity": tailor_weekly_capacity,
            "utilization_pct": utilization_pct,
            "status": status,
        }
        summary.append(entry)
        if status == "OVERLOADED":
            overloaded.append(entry)

    return {
        "tailors": summary,
        "overloaded_count": len(overloaded),
        "total_backlog_units": sum(load_by_tailor.values()),
    }
