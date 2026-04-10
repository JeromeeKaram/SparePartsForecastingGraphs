from __future__ import annotations

import csv
from datetime import date, datetime, timedelta
from pathlib import Path


FORECAST_FILE = Path(__file__).with_name("ml_forecast_weekly_NovDec25.csv")
PARTS_AVAILABLE_FILE = Path(__file__).with_name("ml_Parts_Available_NovDec25.csv")

MOCK_INVENTORY_DATA = [
    {"Item": "5313006CL7", "Category": "Raw Material", "Stock": 140, "Reorder Level": 100, "Used Today": 18, "Team": "Line A", "Lead Time Days": 5},
    {"Item": "30G3135CL4", "Category": "Raw Material", "Stock": 82, "Reorder Level": 90, "Used Today": 14, "Team": "Line B", "Lead Time Days": 7},
    {"Item": "30G3203", "Category": "Components", "Stock": 64, "Reorder Level": 50, "Used Today": 9, "Team": "Line A", "Lead Time Days": 4},
    {"Item": "5387222", "Category": "Components", "Stock": 28, "Reorder Level": 35, "Used Today": 6, "Team": "Line C", "Lead Time Days": 9},
    {"Item": "5323254", "Category": "Packaging", "Stock": 210, "Reorder Level": 120, "Used Today": 25, "Team": "Line B", "Lead Time Days": 3},
    {"Item": "5325485", "Category": "Consumables", "Stock": 95, "Reorder Level": 60, "Used Today": 11, "Team": "Line C", "Lead Time Days": 2},
    {"Item": "5311575CL11", "Category": "Components", "Stock": 76, "Reorder Level": 55, "Used Today": 10, "Team": "Line A", "Lead Time Days": 6},
    {"Item": "5311575CL13", "Category": "Components", "Stock": 58, "Reorder Level": 48, "Used Today": 8, "Team": "Line B", "Lead Time Days": 5},
    {"Item": "5313006CL8", "Category": "Raw Material", "Stock": 122, "Reorder Level": 95, "Used Today": 16, "Team": "Line A", "Lead Time Days": 5},
    {"Item": "5313006CL9", "Category": "Raw Material", "Stock": 118, "Reorder Level": 92, "Used Today": 15, "Team": "Line B", "Lead Time Days": 6},
    {"Item": "5313006CL10", "Category": "Raw Material", "Stock": 135, "Reorder Level": 98, "Used Today": 17, "Team": "Line C", "Lead Time Days": 4},
    {"Item": "5311575CL15", "Category": "Components", "Stock": 69, "Reorder Level": 50, "Used Today": 9, "Team": "Line A", "Lead Time Days": 6},
    {"Item": "5311575CL17", "Category": "Components", "Stock": 61, "Reorder Level": 47, "Used Today": 7, "Team": "Line B", "Lead Time Days": 5},
    {"Item": "5311575CL19", "Category": "Components", "Stock": 54, "Reorder Level": 46, "Used Today": 8, "Team": "Line C", "Lead Time Days": 7},
    {"Item": "5323255", "Category": "Packaging", "Stock": 188, "Reorder Level": 115, "Used Today": 21, "Team": "Line A", "Lead Time Days": 3},
    {"Item": "5323256", "Category": "Packaging", "Stock": 176, "Reorder Level": 110, "Used Today": 19, "Team": "Line B", "Lead Time Days": 4},
    {"Item": "5325486", "Category": "Consumables", "Stock": 101, "Reorder Level": 64, "Used Today": 12, "Team": "Line A", "Lead Time Days": 2},
    {"Item": "5325487", "Category": "Consumables", "Stock": 88, "Reorder Level": 58, "Used Today": 10, "Team": "Line B", "Lead Time Days": 3},
    {"Item": "5387223", "Category": "Components", "Stock": 31, "Reorder Level": 36, "Used Today": 5, "Team": "Line A", "Lead Time Days": 8},
    {"Item": "5387224", "Category": "Components", "Stock": 26, "Reorder Level": 34, "Used Today": 6, "Team": "Line B", "Lead Time Days": 9},
    {"Item": "30G3135CL5", "Category": "Raw Material", "Stock": 78, "Reorder Level": 88, "Used Today": 13, "Team": "Line C", "Lead Time Days": 7},
    {"Item": "30G3135CL6", "Category": "Raw Material", "Stock": 85, "Reorder Level": 89, "Used Today": 12, "Team": "Line A", "Lead Time Days": 6},
    {"Item": "30G3204", "Category": "Components", "Stock": 67, "Reorder Level": 52, "Used Today": 11, "Team": "Line B", "Lead Time Days": 4},
    {"Item": "30G3205", "Category": "Components", "Stock": 62, "Reorder Level": 49, "Used Today": 10, "Team": "Line C", "Lead Time Days": 5},
]


def load_distinct_part_numbers() -> list[str]:
    """Return distinct part numbers from the forecast data file."""
    try:
        return [row["Item"] for row in load_inventory_data(use_mock=False)]
    except NotImplementedError:
        return []


def load_inventory_data_from_forecast() -> list[dict]:
    """Build dashboard inventory rows from the forecast file."""
    if not FORECAST_FILE.exists():
        return []

    availability_by_part = load_parts_availability()
    recent_availability_by_part = load_parts_availability_last_30_days()
    forecast_window_by_part = load_forecast_window_metrics()
    grouped_parts: dict[str, dict[str, float | int]] = {}
    with FORECAST_FILE.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        if "part_no" not in (reader.fieldnames or []):
            return []

        for row in reader:
            part_no = (row.get("part_no") or "").strip()
            if not part_no:
                continue

            part_metrics = grouped_parts.setdefault(
                part_no,
                {
                    "weeks": 0,
                    "predicted_total": 0.0,
                    "predicted_mean": 0.0,
                    "predicted_p80": 0.0,
                },
            )
            part_metrics["weeks"] += 1
            part_metrics["predicted_total"] += float(row.get("predicted_qty_total") or 0)
            part_metrics["predicted_mean"] += float(row.get("predicted_qty_mean") or 0)
            part_metrics["predicted_p80"] += float(row.get("predicted_qty_p80") or 0)

    inventory_rows: list[dict] = []
    for part_no in sorted(grouped_parts):
        part_metrics = grouped_parts[part_no]
        weeks = max(int(part_metrics["weeks"]), 1)
        avg_daily_usage = max(round(float(part_metrics["predicted_mean"]) / weeks), 1)
        reorder_level = max(round(float(part_metrics["predicted_p80"]) / weeks), avg_daily_usage)
        availability = availability_by_part.get(part_no, {})
        recent_availability = recent_availability_by_part.get(part_no, {})
        consumed = int(availability.get("Consumed", avg_daily_usage))
        stock = int(
            availability.get(
                "Available",
                max(round(float(part_metrics["predicted_total"]) * 1.5), reorder_level + avg_daily_usage),
            )
        )
        inventory_rows.append(
            {
                "Item": part_no,
                "Category": "Forecasted Parts",
                "Stock": stock,
                "Reorder Level": reorder_level,
                "Used Today": consumed,
                "Available In Last 30 Days": int(recent_availability.get("Available", 0)),
                "Forecast Requirement Next 30 Days": int(
                    forecast_window_by_part.get(part_no, {}).get("Forecast Requirement", 0)
                ),
                "Team": "Forecast",
                "Lead Time Days": (sum(ord(char) for char in part_no) % 9) + 2,
            }
        )

    return inventory_rows


def load_parts_availability() -> dict[str, dict[str, int]]:
    """Return cumulative available and consumed quantities by part number through today."""
    return _load_parts_availability_in_window()


def load_weekly_availability_series(
    part_numbers: set[str] | None = None,
) -> list[dict[str, int | str]]:
    """Return weekly available and consumed totals for the selected part numbers."""
    if not PARTS_AVAILABLE_FILE.exists():
        return []

    weekly_totals: dict[date, dict[str, int]] = {}
    with PARTS_AVAILABLE_FILE.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        fieldnames = set(reader.fieldnames or [])
        if not {"week", "part_no", "Available", "Consumed"}.issubset(fieldnames):
            return []

        for row in reader:
            part_no = (row.get("part_no") or "").strip()
            if not part_no:
                continue
            if part_numbers is not None and part_no not in part_numbers:
                continue

            week_value = (row.get("week") or "").strip()
            try:
                week_date = datetime.strptime(week_value, "%m/%d/%Y").date()
            except ValueError:
                continue

            week_bucket = weekly_totals.setdefault(
                week_date,
                {"Available": 0, "Consumed": 0},
            )
            week_bucket["Available"] += int(float(row.get("Available") or 0))
            week_bucket["Consumed"] += int(float(row.get("Consumed") or 0))

    weekly_rows = []
    for week_date in sorted(weekly_totals):
        week_bucket = weekly_totals[week_date]
        weekly_rows.append(
            {
                "Period": f"Week of {week_date.strftime('%b')} {week_date.day}",
                "Year": str(week_date.year),
                "Inventory": week_bucket["Available"],
                "Consumption": week_bucket["Consumed"],
            }
        )

    return weekly_rows


def load_parts_availability_last_30_days() -> dict[str, dict[str, int]]:
    """Return cumulative available and consumed quantities by part number for the latest 30-day availability window."""
    window_end = min(date.today(), _get_parts_availability_max_date() or date.today())
    return _load_parts_availability_in_window(
        start_date=window_end - timedelta(days=29),
        end_date=window_end,
    )


def _get_parts_availability_max_date() -> date | None:
    """Return the most recent availability date present in the parts file."""
    if not PARTS_AVAILABLE_FILE.exists():
        return None

    max_date: date | None = None
    with PARTS_AVAILABLE_FILE.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        if "week" not in (reader.fieldnames or []):
            return None

        for row in reader:
            week_value = (row.get("week") or "").strip()
            try:
                week_date = datetime.strptime(week_value, "%m/%d/%Y").date()
            except ValueError:
                continue

            if max_date is None or week_date > max_date:
                max_date = week_date

    return max_date


def _load_parts_availability_in_window(
    start_date: date | None = None,
    end_date: date | None = None,
) -> dict[str, dict[str, int]]:
    """Return summed available and consumed quantities by part number within the given date window."""
    if not PARTS_AVAILABLE_FILE.exists():
        return {}

    availability_by_part: dict[str, dict[str, int]] = {}
    with PARTS_AVAILABLE_FILE.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        fieldnames = set(reader.fieldnames or [])
        if not {"part_no", "Available", "Consumed"}.issubset(fieldnames):
            return {}

        for row in reader:
            part_no = (row.get("part_no") or "").strip()
            if not part_no:
                continue

            week_value = (row.get("week") or "").strip()
            try:
                week_date = datetime.strptime(week_value, "%m/%d/%Y").date()
            except ValueError:
                continue

            if start_date is not None and week_date < start_date:
                continue
            if end_date is not None and week_date > end_date:
                continue

            part_totals = availability_by_part.setdefault(
                part_no,
                {"Available": 0, "Consumed": 0},
            )
            part_totals["Available"] += int(float(row.get("Available") or 0))
            part_totals["Consumed"] += int(float(row.get("Consumed") or 0))

    return availability_by_part


def load_forecast_window_metrics() -> dict[str, dict[str, int]]:
    """Return next-30-day forecast requirement sums by part."""
    if not FORECAST_FILE.exists():
        return {}

    start_date = date.today() + timedelta(days=1)
    end_date = start_date + timedelta(days=29)
    forecast_by_part: dict[str, dict[str, int]] = {}

    with FORECAST_FILE.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        fieldnames = {name.lower() for name in (reader.fieldnames or [])}
        required_columns = {"week", "part_no", "forecast_requirement"}
        if not required_columns.issubset(fieldnames):
            return {}

        for row in reader:
            part_no = (row.get("part_no") or "").strip()
            if not part_no:
                continue

            week_value = (row.get("week") or "").strip()
            try:
                week_date = datetime.strptime(week_value, "%m/%d/%Y").date()
            except ValueError:
                continue

            if week_date < start_date or week_date > end_date:
                continue

            part_totals = forecast_by_part.setdefault(
                part_no,
                {"Forecast Requirement": 0},
            )
            part_totals["Forecast Requirement"] += int(float(row.get("Forecast_Requirement") or 0))

    return forecast_by_part


def load_inventory_data(use_mock: bool = True) -> list[dict]:
    """Return inventory data for the dashboard.

    Replace the mock branch with a database/API implementation when real data is ready.
    """
    forecast_rows = load_inventory_data_from_forecast()
    if forecast_rows:
        return forecast_rows

    if use_mock:
        return [row.copy() for row in MOCK_INVENTORY_DATA]

    raise NotImplementedError("Real inventory data source is not wired yet.")
