import math
import tkinter as tk


class InventoryGaugeChart:
    def _interpolate_color(self, start: tuple[int, int, int], end: tuple[int, int, int], ratio: float) -> str:
        red = int(start[0] + (end[0] - start[0]) * ratio)
        green = int(start[1] + (end[1] - start[1]) * ratio)
        blue = int(start[2] + (end[2] - start[2]) * ratio)
        return f"#{red:02x}{green:02x}{blue:02x}"

    def draw(self, canvas: tk.Canvas, selected_rows: list[dict]) -> None:
        canvas.delete("all")
        canvas.update_idletasks()

        width = max(canvas.winfo_width(), 280)
        height = max(canvas.winfo_height(), 220)
        canvas.create_text(
            18,
            18,
            text="Inventory vs Sales",
            anchor="w",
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

        cx = width / 2
        cy = height - 34
        radius = min(width * 0.28, height * 0.55)
        bbox = (cx - radius, cy - radius, cx + radius, cy + radius)

        for step in range(18):
            segment_start = step * 10
            color_ratio = (17 - step) / 17 if 17 else 0
            segment_color = self._interpolate_color((220, 88, 80), (78, 179, 112), color_ratio)
            canvas.create_arc(bbox, start=segment_start, extent=10, style="arc", outline=segment_color, width=22)

        needle_angle = 180 - (180 * health_ratio)
        angle_radians = math.radians(needle_angle)
        needle_length = radius - 18
        needle_x = cx + needle_length * math.cos(angle_radians)
        needle_y = cy - needle_length * math.sin(angle_radians)
        canvas.create_line(cx, cy, needle_x, needle_y, fill="#24344d", width=4)
        canvas.create_oval(cx - 7, cy - 7, cx + 7, cy + 7, fill="#24344d", outline="")

        canvas.create_text(
            cx - radius + 8,
            cy + 10,
            text="0%",
            anchor="w",
            font=("Segoe UI", 9),
            fill="#7d8ca3",
        )
        canvas.create_text(
            cx + radius - 8,
            cy + 10,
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
        canvas.create_text(
            width / 2,
            cy - radius / 2 + 34,
            text=f"Inventory: {total_inventory}   Sales: {total_sales}",
            font=("Segoe UI", 10),
            fill="#5b6b82",
        )
