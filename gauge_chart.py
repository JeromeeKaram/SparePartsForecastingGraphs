import math
import tkinter as tk


class InventoryGaugeChart:
    def draw(self, canvas: tk.Canvas, selected_rows: list[dict]) -> None:
        canvas.delete("all")
        canvas.update_idletasks()

        width = max(canvas.winfo_width(), 280)
        height = max(canvas.winfo_height(), 220)
        title_y = 2
        gauge_top_padding = 76
        gauge_bottom_padding = 54
        canvas.create_text(
            width / 2,
            title_y,
            text="Inventory Vs Consumption",
            anchor="n",
            font=("Segoe UI", 12, "bold"),
            fill="#24344d",
        )

        if not selected_rows:
            canvas.create_text(
                width / 2,
                height / 2,
                text="No data available",
                font=("Segoe UI", 12),
                fill="#6b778c",
            )
            return

        total_inventory = sum(item["Stock"] for item in selected_rows)
        total_sales = sum(item["Used Today"] for item in selected_rows)
        total_activity = max(total_inventory + total_sales, 1)
        health_ratio = total_inventory / total_activity

        canvas.create_text(
            width - 8,
            28,
            text=f"Inventory: {total_inventory}",
            anchor="ne",
            font=("Segoe UI", 10),
            fill="#5b6b82",
        )
        canvas.create_text(
            width - 8,
            46,
            text=f"Consumption: {total_sales}",
            anchor="ne",
            font=("Segoe UI", 10),
            fill="#5b6b82",
        )

        cx = width / 2
        available_height = max(height - gauge_top_padding - 20, 80)
        radius = min(width * 0.32, available_height - 6)
        cy = gauge_top_padding + radius
        bbox = (cx - radius, cy - radius, cx + radius, cy + radius)

        color_zones = [
            (120, 60, "#dc5850"),
            (60, 60, "#e7b64a"),
            (0, 60, "#4eb370"),
        ]
        for start, extent, color in color_zones:
            canvas.create_arc(bbox, start=start, extent=extent, style="arc", outline=color, width=22)

        needle_angle = 180 - (180 * health_ratio)
        angle_radians = math.radians(needle_angle)
        needle_length = radius - 18
        needle_x = cx + needle_length * math.cos(angle_radians)
        needle_y = cy - needle_length * math.sin(angle_radians)
        canvas.create_line(cx, cy, needle_x, needle_y, fill="#24344d", width=4)
        canvas.create_oval(cx - 7, cy - 7, cx + 7, cy + 7, fill="#24344d", outline="")

        canvas.create_text(
            cx - radius + 8,
            cy + 8,
            text="0%",
            anchor="w",
            font=("Segoe UI", 9),
            fill="#7d8ca3",
        )
        canvas.create_text(
            cx + radius - 8,
            cy + 8,
            text="100%",
            anchor="e",
            font=("Segoe UI", 9),
            fill="#7d8ca3",
        )
        canvas.create_text(
            width / 2,
            cy - radius / 2 + 8,
            text=f"{round(health_ratio * 100)}%",
            font=("Segoe UI", 18, "bold"),
            fill="#24344d",
        )
