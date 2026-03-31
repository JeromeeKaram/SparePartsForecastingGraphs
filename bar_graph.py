import tkinter as tk


class MonthlyBarGraph:
    MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]

    def get_monthly_data(self, selected_rows: list[dict]) -> list[dict]:
        if not selected_rows:
            return []

        total_stock = sum(item["Stock"] for item in selected_rows)
        total_used = sum(item["Used Today"] for item in selected_rows)
        total_reorder = sum(item["Reorder Level"] for item in selected_rows)

        monthly_data = []
        for index, month in enumerate(self.MONTHS, start=1):
            inventory_value = max(total_stock - (index - 1) * max(total_used // 2, 1), total_reorder)
            sales_value = total_used * (index + 1)
            turnover_value = round(sales_value / max(inventory_value, 1), 2)
            monthly_data.append(
                {
                    "Month": month,
                    "Inventory": inventory_value,
                    "Sales": sales_value,
                    "Inventory Turnover": turnover_value,
                }
            )
        return monthly_data

    def draw(self, canvas: tk.Canvas, selected_rows: list[dict]) -> None:
        canvas.delete("all")
        canvas.update_idletasks()

        width = max(canvas.winfo_width(), 760)
        height = max(canvas.winfo_height(), 150)
        left_pad = 56
        right_pad = 24
        top_pad = 28
        bottom_pad = 48

        canvas.create_text(
            left_pad,
            14,
            text="Inventory, Sales, and Inventory Turnover by Month",
            anchor="w",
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
            max(row["Inventory"], row["Sales"], int(row["Inventory Turnover"] * 100))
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
        bar_width = max(10, min(18, (group_width - 18) / 3))

        for index, row in enumerate(monthly_data):
            group_left = chart_left + index * group_width
            bars = [
                ("Inventory", row["Inventory"], "#5b8def"),
                ("Sales", row["Sales"], "#51b37f"),
                ("Inventory Turnover", int(row["Inventory Turnover"] * 100), "#e08a5a"),
            ]
            cluster_left = group_left + 10
            cluster_right = cluster_left + (3 * bar_width) + (2 * 4)

            for offset, (_label, value, color) in enumerate(bars):
                x0 = cluster_left + offset * (bar_width + 4)
                x1 = x0 + bar_width
                bar_height = (value / max_value) * (chart_height - 8)
                y0 = chart_bottom - bar_height
                canvas.create_rectangle(x0, y0, x1, chart_bottom, fill=color, outline="")

            canvas.create_text(
                (cluster_left + cluster_right) / 2,
                chart_bottom + 16,
                text=row["Month"],
                font=("Segoe UI", 9),
                fill="#445069",
            )

        legend_items = [
            ("Inventory", "#5b8def"),
            ("Sales", "#51b37f"),
            ("Inventory Turnover", "#e08a5a"),
        ]
        legend_x = chart_right - 300
        for label, color in legend_items:
            canvas.create_rectangle(legend_x, 10, legend_x + 12, 22, fill=color, outline="")
            canvas.create_text(legend_x + 18, 16, text=label, anchor="w", font=("Segoe UI", 9), fill="#445069")
            legend_x += 96 if label != "Inventory Turnover" else 140


class InventoryByItemBarGraph:
    def draw(self, canvas: tk.Canvas, selected_rows: list[dict], all_rows: list[dict]) -> None:
        canvas.delete("all")
        canvas.update_idletasks()

        width = max(canvas.winfo_width(), 420)
        height = max(canvas.winfo_height(), 220)
        left_pad = 130
        right_pad = 24
        top_pad = 30
        bottom_pad = 18

        canvas.create_text(
            18,
            16,
            text="Inventory by Item",
            anchor="w",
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
