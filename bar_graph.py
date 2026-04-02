from datetime import date, timedelta

import tkinter as tk


class MonthlyBarGraph:
    START_DATE = date(2026, 1, 1)

    def get_day_labels(self) -> list[str]:
        return [
            f"{(self.START_DATE + timedelta(days=offset)).strftime('%b')} {(self.START_DATE + timedelta(days=offset)).day} {(self.START_DATE + timedelta(days=offset)).year}"
            for offset in range(7)
        ]

    def get_monthly_data(self, selected_rows: list[dict]) -> list[dict]:
        if not selected_rows:
            return []

        total_stock = sum(item["Stock"] for item in selected_rows)
        total_consumption = sum(item["Used Today"] for item in selected_rows)
        day_labels = self.get_day_labels()

        daily_data = []
        for index, day in enumerate(day_labels):
            daily_consumption = max(total_consumption + (index * 2), 1)
            inventory_value = max(total_stock - (index * daily_consumption), 0)
            daily_data.append(
                {
                    "Day": day,
                    "Inventory": inventory_value,
                    "Consumption": daily_consumption,
                }
            )
        return daily_data

    def draw(self, canvas: tk.Canvas, selected_rows: list[dict]) -> None:
        canvas.delete("all")
        canvas.update_idletasks()

        width = max(canvas.winfo_width(), 760)
        height = max(canvas.winfo_height(), 210)
        left_pad = 56
        right_pad = 24
        top_pad = 52
        bottom_pad = 56

        canvas.create_text(
            width / 2,
            14,
            text="Inventory Available Vs Inventory Consumed",
            anchor="n",
            font=("Segoe UI", 12, "bold"),
            fill="#24344d",
        )

        monthly_data = self.get_monthly_data(selected_rows)
        if not monthly_data:
            canvas.create_text(
                width / 2,
                height / 2,
                text="No data available",
                font=("Segoe UI", 12),
                fill="#6b778c",
            )
            return

        chart_left = left_pad
        chart_top = top_pad
        chart_right = width - right_pad
        chart_bottom = height - bottom_pad
        chart_height = chart_bottom - chart_top
        chart_width = chart_right - chart_left

        max_value = max(
            max(row["Inventory"], row["Consumption"])
            for row in monthly_data
        )
        max_value = max(max_value, 1)

        canvas.create_line(chart_left, chart_top, chart_left, chart_bottom, fill="#9aa7b8", width=1)
        canvas.create_line(chart_left, chart_bottom, chart_right, chart_bottom, fill="#9aa7b8", width=1)

        steps = 4
        for step in range(steps + 1):
            y = chart_bottom - (chart_height * step / steps)
            value = int(max_value * step / steps)
            canvas.create_line(chart_left - 4, y, chart_right, y, fill="#dbe4ef", width=1)
            canvas.create_text(chart_left - 10, y, text=str(value), anchor="e", font=("Segoe UI", 9), fill="#6b778c")

        group_width = chart_width / len(monthly_data)
        bar_width = max(16, min(32, (group_width - 18) / 2))

        for index, row in enumerate(monthly_data):
            group_left = chart_left + index * group_width
            bars = [
                ("Inventory Available", row["Inventory"], "#5b8def"),
                ("Inventory Consumed", row["Consumption"], "#51b37f"),
            ]
            cluster_left = group_left + 8
            cluster_right = cluster_left + (2 * bar_width) + 4

            for offset, (_label, value, color) in enumerate(bars):
                x0 = cluster_left + offset * (bar_width + 4)
                x1 = x0 + bar_width
                bar_height = (value / max_value) * (chart_height - 8)
                y0 = chart_bottom - bar_height
                canvas.create_rectangle(x0, y0, x1, chart_bottom, fill=color, outline="")

            canvas.create_text(
                (cluster_left + cluster_right) / 2,
                chart_bottom + 10,
                text=row["Day"],
                anchor="n",
                font=("Segoe UI", 9),
                fill="#445069",
            )

        legend_items = [
            ("Inventory Available", "#5b8def"),
            ("Inventory Consumed", "#51b37f"),
        ]
        legend_x = chart_right - 170
        legend_y = 10
        for label, color in legend_items:
            canvas.create_rectangle(legend_x, legend_y, legend_x + 12, legend_y + 12, fill=color, outline="")
            canvas.create_text(
                legend_x + 18,
                legend_y + 6,
                text=label,
                anchor="w",
                font=("Segoe UI", 9),
                fill="#445069",
            )
            legend_y += 18


class InventoryByItemBarGraph:
    def draw(self, canvas: tk.Canvas, selected_rows: list[dict], all_rows: list[dict]) -> None:
        canvas.delete("all")
        canvas.update_idletasks()

        width = max(canvas.winfo_width(), 420)
        height = max(canvas.winfo_height(), 220)
        left_pad = 130
        right_pad = 24
        top_pad = 38
        bottom_pad = 18

        canvas.create_text(
            width / 2,
            0,
            text="Inventory by Item",
            anchor="n",
            font=("Segoe UI", 12, "bold"),
            fill="#24344d",
        )

        rows_to_plot = all_rows if len(selected_rows) != 1 else selected_rows
        if not rows_to_plot:
            canvas.create_text(
                width / 2,
                height / 2,
                text="No data available",
                font=("Segoe UI", 12),
                fill="#6b778c",
            )
            return

        chart_left = left_pad
        chart_top = top_pad
        chart_right = width - right_pad
        chart_bottom = height - bottom_pad
        chart_width = chart_right - chart_left
        chart_height = chart_bottom - chart_top

        max_value = max(row["Stock"] for row in rows_to_plot)
        max_value = max(max_value, 1)

        canvas.create_line(chart_left, chart_top, chart_left, chart_bottom, fill="#9aa7b8", width=1)

        row_height = chart_height / len(rows_to_plot)
        bar_height = min(20, row_height * 0.58)

        for index, row in enumerate(rows_to_plot):
            y = chart_top + row_height * index + (row_height / 2)
            bar_width = (row["Stock"] / max_value) * (chart_width - 12)
            x0 = chart_left
            x1 = chart_left + bar_width
            y0 = y - (bar_height / 2)
            y1 = y + (bar_height / 2)

            canvas.create_text(
                chart_left - 10,
                y,
                text=row["Item"],
                anchor="e",
                font=("Segoe UI", 9),
                fill="#445069",
            )
            canvas.create_rectangle(x0, y0, x1, y1, fill="#5b8def", outline="")
            canvas.create_text(
                x1 + 8,
                y,
                text=str(row["Stock"]),
                anchor="w",
                font=("Segoe UI", 9, "bold"),
                fill="#355caa",
            )
