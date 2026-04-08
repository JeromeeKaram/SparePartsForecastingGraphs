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


def load_inventory_data(use_mock: bool = True) -> list[dict]:
    """Return inventory data for the dashboard.

    Replace the mock branch with a database/API implementation when real data is ready.
    """
    if use_mock:
        return [row.copy() for row in MOCK_INVENTORY_DATA]

    raise NotImplementedError("Real inventory data source is not wired yet.")
