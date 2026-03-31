import tkinter as tk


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
