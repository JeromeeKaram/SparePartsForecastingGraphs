import tkinter as tk
import ctypes
from bar_graph import InventoryByItemBarGraph, MonthlyBarGraph
from gauge_chart import InventoryGaugeChart


class Dashboard:
    TITLE = "PW1100 Automatic ordering system for component and spares"
    INVENTORY_DATA = [
        {"Item": "5313006CL7", "Category": "Raw Material", "Stock": 140, "Reorder Level": 100, "Used Today": 18, "Team": "Line A", "Lead Time Days": 5},
        {"Item": "30G3135CL4", "Category": "Raw Material", "Stock": 82, "Reorder Level": 90, "Used Today": 14, "Team": "Line B", "Lead Time Days": 7},
        {"Item": "30G3203", "Category": "Components", "Stock": 64, "Reorder Level": 50, "Used Today": 9, "Team": "Line A", "Lead Time Days": 4},
        {"Item": "5387222", "Category": "Components", "Stock": 28, "Reorder Level": 35, "Used Today": 6, "Team": "Line C", "Lead Time Days": 9},
        {"Item": "5323254", "Category": "Packaging", "Stock": 210, "Reorder Level": 120, "Used Today": 25, "Team": "Line B", "Lead Time Days": 3},
        {"Item": "5325485", "Category": "Consumables", "Stock": 95, "Reorder Level": 60, "Used Today": 11, "Team": "Line C", "Lead Time Days": 2},
        {"Item": "5311575CL11", "Category": "Components", "Stock": 76, "Reorder Level": 55, "Used Today": 10, "Team": "Line A", "Lead Time Days": 6},
        {"Item": "5311575CL13", "Category": "Components", "Stock": 58, "Reorder Level": 48, "Used Today": 8, "Team": "Line B", "Lead Time Days": 5},
    ]

    def __init__(self) -> None:
        self.rows = self.prepare_data()
        self.spare_parts = ["ALL"] + [item["Item"] for item in self.rows]
        self.selected_parts: dict[str, tk.BooleanVar] = {}
        self.selected_parts_label: tk.StringVar | None = None
        self.metric_vars: dict[str, tk.StringVar] = {}
        self.chart_canvas: tk.Canvas | None = None
        self.fuel_canvas: tk.Canvas | None = None
        self.middle_chart_canvas: tk.Canvas | None = None
        self.bar_graph = MonthlyBarGraph()
        self.inventory_by_item_graph = InventoryByItemBarGraph()
        self.gauge_chart = InventoryGaugeChart()

        self.root = tk.Tk()
        self.root.title(self.TITLE)
        self.root.configure(bg="#eef3f8")
        self.root.state("zoomed")
        self.selected_parts_label = tk.StringVar(master=self.root, value="ALL")
        self.disable_maximize_button()

    def disable_maximize_button(self) -> None:
        if self.root.tk.call("tk", "windowingsystem") != "win32":
            return

        self.root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
        style = ctypes.windll.user32.GetWindowLongW(hwnd, -16)
        style &= ~0x00010000  # WS_MAXIMIZEBOX
        ctypes.windll.user32.SetWindowLongW(hwnd, -16, style)
        ctypes.windll.user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, 0x0027)

    def prepare_data(self) -> list[dict]:
        enriched = []
        for item in self.INVENTORY_DATA:
            row = item.copy()
            row["Status"] = "Low Stock" if row["Stock"] <= row["Reorder Level"] else "Healthy"
            enriched.append(row)
        return enriched

    def get_selected_rows(self) -> list[dict]:
        if self.selected_parts.get("ALL", tk.BooleanVar(value=True)).get():
            return self.rows
        selected_items = {
            item
            for item, selected in self.selected_parts.items()
            if item != "ALL" and selected.get()
        }
        return [row for row in self.rows if row["Item"] in selected_items]

    def refresh_selection_label(self) -> None:
        if self.selected_parts_label is None:
            return

        if self.selected_parts["ALL"].get():
            self.selected_parts_label.set("ALL")
            return

        selected_items = [
            item for item in self.spare_parts[1:] if self.selected_parts[item].get()
        ]
        if not selected_items:
            self.selected_parts["ALL"].set(True)
            self.selected_parts_label.set("ALL")
            return

        if len(selected_items) <= 2:
            self.selected_parts_label.set(", ".join(selected_items))
        else:
            self.selected_parts_label.set(f"{len(selected_items)} items selected")

    def apply_spare_part_selection(self, item: str) -> None:
        if item == "ALL":
            if self.selected_parts["ALL"].get():
                for part in self.spare_parts[1:]:
                    self.selected_parts[part].set(False)
            else:
                if not any(self.selected_parts[part].get() for part in self.spare_parts[1:]):
                    self.selected_parts["ALL"].set(True)
        else:
            if self.selected_parts[item].get():
                self.selected_parts["ALL"].set(False)
            elif not any(self.selected_parts[part].get() for part in self.spare_parts[1:]):
                self.selected_parts["ALL"].set(True)

        self.refresh_selection_label()
        self.update_metrics()

    def on_spare_part_toggle(self, item: str) -> None:
        self.root.after_idle(lambda selected_item=item: self.apply_spare_part_selection(selected_item))

    def update_metrics(self, _event=None) -> None:
        selected_rows = self.get_selected_rows()
        totals = {
            "Inventory Available": sum(item["Stock"] for item in selected_rows),
            "Inventory Consumption": sum(item["Used Today"] for item in selected_rows),
            "Upcoming Inventory In Next 30 days": sum(item["Reorder Level"] for item in selected_rows),
            "Upcoming Consumption In Next 30 days": sum(item["Lead Time Days"] for item in selected_rows),
            "Inventory Selected": len(selected_rows),
        }
        for label, value in totals.items():
            self.metric_vars[label].set(str(value))
        if self.chart_canvas is not None:
            self.bar_graph.draw(self.chart_canvas, selected_rows)
        if self.middle_chart_canvas is not None:
            self.inventory_by_item_graph.draw(self.middle_chart_canvas, selected_rows, self.rows)
        if self.fuel_canvas is not None:
            self.gauge_chart.draw(self.fuel_canvas, selected_rows)

    def draw_metric_icon(self, canvas: tk.Canvas, title: str) -> None:
        canvas.delete("all")
        canvas.create_oval(8, 8, 52, 52, fill="#ffffff", outline="")

        if title == "Inventory Available":
            canvas.create_rectangle(18, 22, 42, 40, outline="#3f6ea8", width=2)
            canvas.create_line(18, 28, 42, 28, fill="#3f6ea8", width=2)
        elif title == "Inventory Consumption":
            canvas.create_arc(16, 16, 44, 44, start=20, extent=300, style="arc", outline="#3f8f63", width=3)
            canvas.create_line(30, 30, 38, 22, fill="#3f8f63", width=3)
        elif title == "Upcoming Inventory In Next 30 days":
            canvas.create_polygon(30, 14, 46, 44, 14, 44, fill="#d47a64", outline="")
            canvas.create_text(30, 35, text="!", fill="#ffffff", font=("Segoe UI", 14, "bold"))
        elif title == "Upcoming Consumption In Next 30 days":
            canvas.create_oval(16, 16, 44, 44, outline="#8b68b3", width=3)
            canvas.create_line(30, 30, 30, 21, fill="#8b68b3", width=3)
            canvas.create_line(30, 30, 38, 34, fill="#8b68b3", width=3)
        elif title == "Inventory Selected":
            canvas.create_rectangle(16, 18, 44, 42, outline="#4b7f8c", width=2)
            canvas.create_line(22, 25, 38, 25, fill="#4b7f8c", width=2)
            canvas.create_line(22, 31, 38, 31, fill="#4b7f8c", width=2)
            canvas.create_line(22, 37, 32, 37, fill="#4b7f8c", width=2)

    def build_metric_card(self, parent: tk.Widget, title: str, value: str, bg: str) -> None:
        card = tk.Frame(parent, bg=bg, bd=0, highlightthickness=0, padx=10, pady=4)
        if title in {"Inventory Selected", "Inventory Available"}:
            card.pack(side="left", fill="y", expand=False, padx=6)
            card.configure(width=185)
            card.pack_propagate(False)
        else:
            card.pack(side="left", fill="both", expand=True, padx=6)

        content = tk.Frame(card, bg=bg)
        content.pack(fill="both", expand=True)

        icon_frame = tk.Frame(content, bg=bg, width=64)
        icon_frame.pack(side="left", fill="y")
        icon_frame.pack_propagate(False)

        icon_canvas = tk.Canvas(
            icon_frame,
            width=60,
            height=60,
            bg=bg,
            highlightthickness=0,
            bd=0,
        )
        icon_canvas.pack(expand=True)
        self.draw_metric_icon(icon_canvas, title)

        text_frame = tk.Frame(content, bg=bg)
        text_frame.pack(side="left", fill="both", expand=True)

        tk.Label(
            text_frame,
            text=title,
            font=("Segoe UI", 7, "bold"),
            fg="#445069",
            bg=bg,
            wraplength=220,
            justify="center",
        ).pack(anchor="center", pady=(2, 0))
        self.metric_vars[title] = tk.StringVar(value=value)
        tk.Label(
            text_frame,
            textvariable=self.metric_vars[title],
            font=("Segoe UI", 18, "bold"),
            fg="#152238",
            bg=bg,
        ).pack(anchor="center", pady=(2, 0))

    def build(self) -> None:
        main = tk.Frame(self.root, bg="#eef3f8", padx=0, pady=0)
        main.pack(fill="both", expand=True)

        panel = tk.Frame(main, bg="white", padx=20, pady=16)
        panel.pack(fill="both", expand=True)

        title_block = tk.Frame(panel, bg="white")
        title_block.pack(fill="x", pady=(0, 12))

        tk.Label(
            title_block,
            text=self.TITLE,
            font=("Segoe UI", 22, "bold"),
            fg="#152238",
            bg="white",
        ).pack(anchor="w", pady=(0, 0))

        subheader_row = tk.Frame(title_block, bg="white")
        subheader_row.pack(fill="x", pady=(0, 0))

        tk.Label(
            subheader_row,
            text="Inventory Overview of Inventory Available Vs Inventory Consumption",
            font=("Segoe UI", 11),
            fg="#5b6b82",
            bg="white",
        ).pack(side="left", anchor="w")

        dropdown_frame = tk.Frame(subheader_row, bg="white")
        dropdown_frame.pack(side="right", anchor="e")

        tk.Label(
            dropdown_frame,
            text="Select Inventory",
            font=("Segoe UI", 10, "bold"),
            fg="#445069",
            bg="white",
        ).pack(anchor="w")

        for part in self.spare_parts:
            self.selected_parts[part] = tk.BooleanVar(value=(part == "ALL"))

        spare_parts_dropdown = tk.Menubutton(
            dropdown_frame,
            textvariable=self.selected_parts_label,
            width=32,
            font=("Segoe UI", 10),
            bg="white",
            fg="#152238",
            activebackground="#eef3f8",
            activeforeground="#152238",
            relief="solid",
            bd=1,
            anchor="w",
            direction="below",
            padx=10,
            pady=6,
        )
        spare_parts_dropdown.pack(anchor="w", pady=(6, 0))
        spare_parts_menu = tk.Menu(spare_parts_dropdown, tearoff=0)
        spare_parts_dropdown.configure(menu=spare_parts_menu)
        for part in self.spare_parts:
            spare_parts_menu.add_checkbutton(
                label=part,
                variable=self.selected_parts[part],
                command=lambda selected_part=part: self.on_spare_part_toggle(selected_part),
            )

        metrics_panel = tk.Frame(
            panel,
            bg="#f6f8fb",
            padx=10,
            pady=10,
            highlightbackground="#d9e2ec",
            highlightthickness=1,
            bd=0,
        )
        metrics_panel.pack(fill="x", pady=(0, 10))

        metrics = tk.Frame(metrics_panel, bg="#f6f8fb")
        metrics.pack(fill="x")
        self.build_metric_card(metrics, "Inventory Selected", "0", "#e8f5f7")
        self.build_metric_card(metrics, "Inventory Available", "0", "#f7ece7")
        self.build_metric_card(metrics, "Inventory Consumption", "0", "#e3f7e8")
        self.build_metric_card(metrics, "Upcoming Inventory In Next 30 days", "0", "#dcecff")
        self.build_metric_card(metrics, "Upcoming Consumption In Next 30 days", "0", "#fffbea")

        chart_panel = tk.Frame(
            panel,
            bg="#f6f8fb",
            padx=10,
            pady=10,
            highlightbackground="#d9e2ec",
            highlightthickness=1,
            bd=0,
        )
        chart_panel.pack(fill="x", pady=(0, 10))

        chart_frame = tk.Frame(chart_panel, bg="white", padx=12, pady=12, height=200)
        chart_frame.pack(fill="x", expand=False)
        chart_frame.pack_propagate(False)

        self.chart_canvas = tk.Canvas(
            chart_frame,
            bg="white",
            highlightthickness=0,
            bd=0,
            height=176,
        )
        self.chart_canvas.pack(fill="both", expand=True)
        self.chart_canvas.bind("<Configure>", lambda _event: self.bar_graph.draw(self.chart_canvas, self.get_selected_rows()))

        lower_panel = tk.Frame(
            panel,
            bg="#f6f8fb",
            padx=10,
            pady=10,
            highlightbackground="#d9e2ec",
            highlightthickness=1,
            bd=0,
        )
        lower_panel.pack(fill="x", pady=(0, 0))

        lower_row = tk.Frame(lower_panel, bg="#f6f8fb", height=270)
        lower_row.pack(fill="x", expand=False)
        lower_row.pack_propagate(False)

        fuel_frame = tk.Frame(lower_row, bg="white", padx=14, pady=14, width=340)
        fuel_frame.pack(side="left", fill="both", expand=False, padx=(0, 8))
        fuel_frame.pack_propagate(False)

        middle_frame = tk.Frame(lower_row, bg="white", padx=14, pady=14)
        middle_frame.pack(side="left", fill="both", expand=True, padx=8)

        self.fuel_canvas = tk.Canvas(
            fuel_frame,
            bg="white",
            highlightthickness=0,
            bd=0,
            height=240,
        )
        self.fuel_canvas.pack(fill="both", expand=True)
        self.fuel_canvas.bind("<Configure>", lambda _event: self.gauge_chart.draw(self.fuel_canvas, self.get_selected_rows()))

        self.middle_chart_canvas = tk.Canvas(
            middle_frame,
            bg="white",
            highlightthickness=0,
            bd=0,
            height=220,
        )
        self.middle_chart_canvas.pack(fill="both", expand=True)
        self.middle_chart_canvas.bind(
            "<Configure>",
            lambda _event: self.inventory_by_item_graph.draw(
                self.middle_chart_canvas,
                self.get_selected_rows(),
                self.rows,
            ),
        )

        self.update_metrics()

    def run(self) -> None:
        self.build()
        self.root.mainloop()
