import tkinter as tk
import ctypes
from bar_graph import InventoryByItemBarGraph, MonthlyBarGraph
from data_source import load_distinct_part_numbers, load_inventory_data
from gauge_chart import InventoryGaugeChart


class Dashboard:
    TITLE = "PW1100 Automatic ordering system for component and spares"
    DROPDOWN_VISIBLE_ROWS = 6
    DROPDOWN_LIST_HEIGHT = 168

    def __init__(self) -> None:
        self.rows = self.prepare_data()
        self.spare_parts = ["ALL"] + self.prepare_spare_parts()
        self.selected_parts: dict[str, tk.BooleanVar] = {}
        self.selected_parts_label: tk.StringVar | None = None
        self.filter_query: tk.StringVar | None = None
        self.filter_trace_id: str | None = None
        self.dropdown_popup: tk.Toplevel | None = None
        self.dropdown_list_frame: tk.Frame | None = None
        self.dropdown_list_container: tk.Frame | None = None
        self.dropdown_canvas: tk.Canvas | None = None
        self.dropdown_canvas_window: int | None = None
        self.dropdown_scrollbar: tk.Scrollbar | None = None
        self.dropdown_result_count = 0
        self.dropdown_toggle_button: tk.Widget | None = None
        self.global_click_bind_id: str | None = None
        self.metric_vars: dict[str, tk.StringVar] = {}
        self.chart_canvas: tk.Canvas | None = None
        self.chart_nav_prev_button: tk.Canvas | None = None
        self.chart_nav_next_button: tk.Canvas | None = None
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
        self.filter_query = tk.StringVar(master=self.root)
        self.disable_maximize_button()
        self.root.bind("<Left>", self.show_previous_chart_period)
        self.root.bind("<Right>", self.show_next_chart_period)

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
        for item in load_inventory_data():
            row = item.copy()
            row["Status"] = "Low Stock" if row["Stock"] <= row["Reorder Level"] else "Healthy"
            enriched.append(row)
        return enriched

    def prepare_spare_parts(self) -> list[str]:
        return load_distinct_part_numbers()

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
        self.bar_graph.reset_window()
        self.update_metrics()

    def on_spare_part_toggle(self, item: str) -> None:
        self.root.after_idle(lambda selected_item=item: self.apply_spare_part_selection(selected_item))

    def get_filtered_parts(self) -> list[str]:
        query = self.filter_query.get().strip().lower() if self.filter_query is not None else ""
        if len(query) < 2:
            filtered_parts = self.spare_parts
        else:
            filtered_parts = [
                part
                for part in self.spare_parts
                if query in part.lower()
            ]

        return sorted(
            filtered_parts,
            key=lambda part: (
                part != "ALL" and not self.selected_parts[part].get(),
                part != "ALL",
                self.spare_parts.index(part),
            ),
        )

    def rebuild_dropdown_items(self) -> None:
        if self.dropdown_list_frame is None:
            return

        for child in self.dropdown_list_frame.winfo_children():
            child.destroy()

        filtered_parts = self.get_filtered_parts()
        self.dropdown_result_count = len(filtered_parts)
        if not filtered_parts:
            tk.Label(
                self.dropdown_list_frame,
                text="No matches found",
                font=("Segoe UI", 9),
                fg="#5b6b82",
                bg="white",
                anchor="w",
            ).pack(fill="x", padx=8, pady=6)
            self.root.after_idle(self.refresh_dropdown_scrollbar)
            return

        for part in filtered_parts:
            checkbox = tk.Checkbutton(
                self.dropdown_list_frame,
                text=part,
                variable=self.selected_parts[part],
                command=lambda selected_part=part: self.on_spare_part_toggle(selected_part),
                font=("Segoe UI", 9),
                bg="white",
                fg="#152238",
                activebackground="#eef3f8",
                activeforeground="#152238",
                selectcolor="white",
                anchor="w",
                padx=8,
                pady=4,
            )
            checkbox.pack(fill="x")
            self.bind_dropdown_scroll_events(checkbox)

        self.root.after_idle(self.refresh_dropdown_scrollbar)

    def refresh_dropdown_scrollbar(self) -> None:
        if (
            self.dropdown_canvas is None
            or self.dropdown_scrollbar is None
            or self.dropdown_list_frame is None
            or self.dropdown_list_container is None
        ):
            return

        self.dropdown_canvas.update_idletasks()
        self.dropdown_canvas.configure(scrollregion=self.dropdown_canvas.bbox("all"))
        list_height = self.dropdown_list_frame.winfo_reqheight()
        self.dropdown_list_container.configure(height=self.DROPDOWN_LIST_HEIGHT)
        self.dropdown_list_container.pack_propagate(False)
        self.dropdown_canvas.configure(height=self.DROPDOWN_LIST_HEIGHT)

        canvas_height = self.dropdown_canvas.winfo_height()

        query = self.filter_query.get().strip() if self.filter_query is not None else ""
        needs_scrollbar = (
            len(query) >= 2 and self.dropdown_result_count > self.DROPDOWN_VISIBLE_ROWS
        ) or list_height > canvas_height

        if not needs_scrollbar:
            self.dropdown_canvas.yview_moveto(0)

    def on_dropdown_mousewheel(self, event) -> str | None:
        if self.dropdown_canvas is None:
            return None

        if event.delta == 0:
            return "break"

        self.dropdown_canvas.yview_scroll(int(-event.delta / 120), "units")
        return "break"

    def bind_dropdown_scroll_events(self, widget: tk.Widget) -> None:
        widget.bind("<MouseWheel>", self.on_dropdown_mousewheel)

    def on_dropdown_canvas_configure(self, event) -> None:
        if self.dropdown_canvas is None or self.dropdown_canvas_window is None:
            return

        self.dropdown_canvas.itemconfigure(self.dropdown_canvas_window, width=event.width)
        self.refresh_dropdown_scrollbar()

    def close_dropdown_popup(self, _event=None) -> None:
        if self.global_click_bind_id is not None:
            self.root.unbind("<Button-1>", self.global_click_bind_id)
            self.global_click_bind_id = None
        if self.dropdown_popup is not None and self.dropdown_popup.winfo_exists():
            self.dropdown_popup.destroy()
        self.dropdown_popup = None
        self.dropdown_list_frame = None
        self.dropdown_list_container = None
        self.dropdown_canvas = None
        self.dropdown_canvas_window = None
        self.dropdown_scrollbar = None
        self.dropdown_result_count = 0

    def handle_global_click(self, event) -> None:
        if self.dropdown_popup is None or not self.dropdown_popup.winfo_exists():
            return

        clicked_widget = event.widget
        if clicked_widget is self.dropdown_toggle_button:
            return

        current = clicked_widget
        while current is not None:
            if current is self.dropdown_popup:
                return
            current = current.master

        self.close_dropdown_popup()

    def open_filter_dropdown(self, anchor_widget: tk.Widget) -> None:
        if self.dropdown_popup is not None and self.dropdown_popup.winfo_exists():
            self.close_dropdown_popup()
            return

        self.dropdown_toggle_button = anchor_widget
        self.dropdown_popup = tk.Toplevel(self.root)
        self.dropdown_popup.configure(bg="#d9e2ec")
        self.dropdown_popup.transient(self.root)
        self.dropdown_popup.title("Select Inventory")
        self.dropdown_popup.resizable(False, False)

        popup_width = 340
        popup_height = 280
        x = anchor_widget.winfo_rootx()
        y = anchor_widget.winfo_rooty() + anchor_widget.winfo_height() + 2
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = min(x, screen_width - popup_width - 12)
        y = min(y, screen_height - popup_height - 48)
        x = max(12, x)
        y = max(12, y)
        self.dropdown_popup.geometry(f"{popup_width}x{popup_height}+{x}+{y}")
        self.dropdown_popup.lift()
        if self.filter_query is not None:
            self.filter_query.set("")

        popup_content = tk.Frame(self.dropdown_popup, bg="white", padx=8, pady=8)
        popup_content.pack(fill="both", expand=True, padx=1, pady=1)

        search_entry = tk.Entry(
            popup_content,
            textvariable=self.filter_query,
            font=("Segoe UI", 10),
            relief="solid",
            bd=1,
        )
        search_entry.pack(fill="x", pady=(0, 8))

        hint_text = "Type at least 2 letters to filter"
        tk.Label(
            popup_content,
            text=hint_text,
            font=("Segoe UI", 8),
            fg="#5b6b82",
            bg="white",
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        list_container = tk.Frame(
            popup_content,
            bg="white",
            height=self.DROPDOWN_LIST_HEIGHT,
        )
        list_container.pack(fill="x", expand=False)
        list_container.pack_propagate(False)
        self.dropdown_list_container = list_container

        canvas_container = tk.Frame(
            list_container,
            bg="white",
            highlightbackground="#c8d5e3",
            highlightthickness=1,
            bd=0,
        )
        canvas_container.pack(side="left", fill="both", expand=True)

        scrollbar_container = tk.Frame(
            list_container,
            bg="#d6e0ea",
            width=24,
            highlightbackground="#9fb2c7",
            highlightthickness=1,
            bd=0,
        )
        scrollbar_container.pack(side="right", fill="y", padx=(6, 0))
        scrollbar_container.pack_propagate(False)

        canvas = tk.Canvas(
            canvas_container,
            bg="white",
            highlightthickness=0,
            bd=0,
            height=self.DROPDOWN_LIST_HEIGHT,
        )
        scrollbar = tk.Scrollbar(
            scrollbar_container,
            orient="vertical",
            command=canvas.yview,
            width=18,
            activebackground="#6f8cab",
            bg="#9fb6cc",
            troughcolor="#e7eef5",
            relief="solid",
            bd=1,
        )
        self.dropdown_canvas = canvas
        self.dropdown_scrollbar = scrollbar
        self.dropdown_list_frame = tk.Frame(canvas, bg="white")

        self.dropdown_list_frame.bind(
            "<Configure>",
            lambda _event: self.refresh_dropdown_scrollbar(),
        )

        self.dropdown_canvas_window = canvas.create_window((0, 0), window=self.dropdown_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind("<Configure>", self.on_dropdown_canvas_configure)
        self.bind_dropdown_scroll_events(canvas)
        self.bind_dropdown_scroll_events(self.dropdown_list_frame)
        self.bind_dropdown_scroll_events(self.dropdown_popup)

        canvas.pack(fill="both", expand=True)
        scrollbar.pack(fill="y", expand=True, padx=2, pady=2)

        self.rebuild_dropdown_items()
        if self.filter_trace_id is None and self.filter_query is not None:
            self.filter_trace_id = self.filter_query.trace_add(
                "write",
                lambda *_args: self.rebuild_dropdown_items(),
            )
        if self.global_click_bind_id is None:
            self.global_click_bind_id = self.root.bind("<Button-1>", self.handle_global_click, add="+")
        self.dropdown_popup.bind("<Escape>", self.close_dropdown_popup)
        self.dropdown_popup.protocol("WM_DELETE_WINDOW", self.close_dropdown_popup)
        search_entry.focus_set()

    def update_metrics(self, _event=None) -> None:
        selected_rows = self.get_selected_rows()
        totals = {
            "Inventory Available": sum(item["Stock"] for item in selected_rows),
            "Inventory Consumed": sum(item["Used Today"] for item in selected_rows),
            "Inventory Stocked In Last 30 Days": sum(
                item.get("Available In Last 30 Days", 0) for item in selected_rows
            ),
            "Upcoming Requirement In Next 30 Days": sum(
                item.get("Forecast Requirement Next 30 Days", 0) for item in selected_rows
            ),
            "Inventory Selected": len(selected_rows),
        }
        for label, value in totals.items():
            self.metric_vars[label].set(str(value))
        self.update_chart_navigation(selected_rows)
        if self.chart_canvas is not None:
            self.bar_graph.draw(self.chart_canvas, selected_rows)
        if self.middle_chart_canvas is not None:
            self.inventory_by_item_graph.draw(self.middle_chart_canvas, selected_rows, self.rows)
        if self.fuel_canvas is not None:
            self.gauge_chart.draw(self.fuel_canvas, selected_rows)

    def update_chart_navigation(self, selected_rows: list[dict] | None = None) -> None:
        rows = selected_rows if selected_rows is not None else self.get_selected_rows()
        if self.chart_nav_prev_button is not None:
            self.set_chart_nav_state(
                self.chart_nav_prev_button,
                enabled=self.bar_graph.can_move_backward(rows),
            )
        if self.chart_nav_next_button is not None:
            self.set_chart_nav_state(
                self.chart_nav_next_button,
                enabled=self.bar_graph.can_move_forward(rows),
            )

    def create_chart_nav_button(
        self,
        parent: tk.Widget,
        label: str,
        command,
    ) -> tk.Canvas:
        button = tk.Canvas(
            parent,
            width=34,
            height=34,
            bg="white",
            highlightthickness=0,
            bd=0,
        )
        button.create_oval(2, 2, 32, 32, fill="white", outline="#c7d3e3", width=1, tags="circle")
        button.create_text(17, 17, text=label, fill="#24344d", font=("Segoe UI", 11, "bold"), tags="label")
        button.bind("<Button-1>", command)
        button.bind("<Enter>", lambda _event, target=button: self.on_chart_nav_hover(target, entering=True))
        button.bind("<Leave>", lambda _event, target=button: self.on_chart_nav_hover(target, entering=False))
        return button

    def set_chart_nav_state(self, button: tk.Canvas, enabled: bool) -> None:
        button.state = "normal" if enabled else "disabled"
        outline = "#c7d3e3" if enabled else "#dfe6ef"
        text_fill = "#24344d" if enabled else "#a8b4c3"
        button.itemconfigure("circle", fill="white", outline=outline)
        button.itemconfigure("label", fill=text_fill)

    def on_chart_nav_hover(self, button: tk.Canvas, entering: bool) -> None:
        if getattr(button, "state", "normal") != "normal":
            return
        button.itemconfigure("circle", fill="#eef3f8" if entering else "white")

    def show_previous_chart_period(self, _event=None) -> str | None:
        selected_rows = self.get_selected_rows()
        if not self.bar_graph.can_move_backward(selected_rows):
            return "break"
        self.bar_graph.move_backward(selected_rows)
        self.update_metrics()
        return "break"

    def show_next_chart_period(self, _event=None) -> str | None:
        selected_rows = self.get_selected_rows()
        if not self.bar_graph.can_move_forward(selected_rows):
            return "break"
        self.bar_graph.move_forward(selected_rows)
        self.update_metrics()
        return "break"

    def draw_metric_icon(self, canvas: tk.Canvas, title: str) -> None:
        canvas.delete("all")
        canvas.create_oval(8, 8, 52, 52, fill="#ffffff", outline="")

        if title == "Inventory Available":
            canvas.create_rectangle(18, 22, 42, 40, outline="#3f6ea8", width=2)
            canvas.create_line(18, 28, 42, 28, fill="#3f6ea8", width=2)
        elif title == "Inventory Consumed":
            canvas.create_arc(16, 16, 44, 44, start=20, extent=300, style="arc", outline="#3f8f63", width=3)
            canvas.create_line(30, 30, 38, 22, fill="#3f8f63", width=3)
        elif title == "Inventory Stocked In Last 30 Days":
            canvas.create_polygon(30, 14, 46, 44, 14, 44, fill="#d47a64", outline="")
            canvas.create_text(30, 35, text="!", fill="#ffffff", font=("Segoe UI", 14, "bold"))
        elif title == "Upcoming Requirement In Next 30 Days":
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

        panel = tk.Frame(main, bg="white", padx=20, pady=8)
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
            text="Inventory Overview of Inventory Available Vs Inventory Consumed",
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

        spare_parts_dropdown = tk.Button(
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
            padx=10,
            pady=6,
            command=lambda: self.open_filter_dropdown(spare_parts_dropdown),
        )
        spare_parts_dropdown.pack(anchor="w", pady=(6, 0))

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
        self.build_metric_card(metrics, "Inventory Consumed", "0", "#e3f7e8")
        self.build_metric_card(metrics, "Inventory Stocked In Last 30 Days", "0", "#dcecff")
        self.build_metric_card(metrics, "Upcoming Requirement In Next 30 Days", "0", "#fffbea")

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

        chart_frame = tk.Frame(chart_panel, bg="white", padx=0, pady=0, height=200)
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
        self.chart_nav_prev_button = self.create_chart_nav_button(
            chart_frame,
            "<",
            self.show_previous_chart_period,
        )
        self.chart_nav_next_button = self.create_chart_nav_button(
            chart_frame,
            ">",
            self.show_next_chart_period,
        )
        self.chart_nav_prev_button.place(relx=0.005, rely=0.5, anchor="w")
        self.chart_nav_next_button.place(relx=0.995, rely=0.5, anchor="e")

        lower_panel = tk.Frame(
            panel,
            bg="#f6f8fb",
            padx=10,
            pady=10,
            highlightbackground="#d9e2ec",
            highlightthickness=1,
            bd=0,
        )
        lower_panel.pack(fill="both", expand=True, pady=(0, 0))

        lower_row = tk.Frame(lower_panel, bg="#f6f8fb")
        lower_row.pack(fill="both", expand=True)

        fuel_frame = tk.Frame(lower_row, bg="white", padx=0, pady=0, width=340)
        fuel_frame.pack(side="left", fill="both", expand=False, padx=0)
        fuel_frame.pack_propagate(False)

        middle_frame = tk.Frame(lower_row, bg="white", padx=0, pady=0)
        middle_frame.pack(side="left", fill="both", expand=True, padx=8)

        self.fuel_canvas = tk.Canvas(
            fuel_frame,
            bg="white",
            highlightthickness=0,
            bd=0,
            height=280,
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
