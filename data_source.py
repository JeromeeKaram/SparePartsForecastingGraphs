from __future__ import annotations


MOCK_INVENTORY_DATA = [
    {"Item": "5313006CL7", "Category": "Raw Material", "Stock": 140, "Reorder Level": 100, "Used Today": 18, "Team": "Line A", "Lead Time Days": 5},
    {"Item": "30G3135CL4", "Category": "Raw Material", "Stock": 82, "Reorder Level": 90, "Used Today": 14, "Team": "Line B", "Lead Time Days": 7},
    {"Item": "30G3203", "Category": "Components", "Stock": 64, "Reorder Level": 50, "Used Today": 9, "Team": "Line A", "Lead Time Days": 4},
    {"Item": "5387222", "Category": "Components", "Stock": 28, "Reorder Level": 35, "Used Today": 6, "Team": "Line C", "Lead Time Days": 9},
    {"Item": "5323254", "Category": "Packaging", "Stock": 210, "Reorder Level": 120, "Used Today": 25, "Team": "Line B", "Lead Time Days": 3},
    {"Item": "5325485", "Category": "Consumables", "Stock": 95, "Reorder Level": 60, "Used Today": 11, "Team": "Line C", "Lead Time Days": 2},
    {"Item": "5311575CL11", "Category": "Components", "Stock": 76, "Reorder Level": 55, "Used Today": 10, "Team": "Line A", "Lead Time Days": 6},
    {"Item": "5311575CL13", "Category": "Components", "Stock": 58, "Reorder Level": 48, "Used Today": 8, "Team": "Line B", "Lead Time Days": 5},
]


def load_inventory_data(use_mock: bool = True) -> list[dict]:
    """Return inventory data for the dashboard.

    Replace the mock branch with a database/API implementation when real data is ready.
    """
    if use_mock:
        return [row.copy() for row in MOCK_INVENTORY_DATA]

    raise NotImplementedError("Real inventory data source is not wired yet.")
