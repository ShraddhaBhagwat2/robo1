# history_screen_full.py
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import requests
import math
import io 
import os
import tempfile
from datetime import datetime

# plotting & exports
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

# -----------------------------
# Configuration - adjust to your environment
# -----------------------------
API_BASE_URL = "http://127.0.0.1:8000"  # <-- change to your API base URL
HISTORY_ENDPOINT = "/api/history"      # <-- change to your endpoint path

# -----------------------------
# Helper: default data shape
# -----------------------------
def empty_month_row(month_name):
    return {
        "month": month_name,
        "positive": 0,
        "negative": 0,
        "high_time": "",
        "low_time": ""
    }

# -----------------------------
# HistoryScreen
# -----------------------------
class HistoryScreen(tk.Frame):
    def __init__(self, root, go_back_callback):
        super().__init__(root)
        self.root = root
        self.go_back_callback = go_back_callback
        
        # Configure frame
        self.configure(bg="white")
        self.pack(fill="both", expand=True)
        
        # UI state
        self.selected_summary = tk.StringVar(value="Monthly")
        self.selected_month = tk.StringVar(value="JANUARY")
        self.selected_year = tk.StringVar(value=str(datetime.now().year))

        # year range till 2050
        self.YEAR_OPTIONS = [str(y) for y in range(2020, 2051)]
        self.MONTH_OPTIONS = [
            "JANUARY","FEBRUARY","MARCH","APRIL","MAY","JUNE",
            "JULY","AUGUST","SEPTEMBER","OCTOBER","NOVEMBER","DECEMBER"
        ]

        # Table / pagination state
        self.page_size = tk.IntVar(value=6)
        self.current_page = 1
        self.data = []            # full dataset returned from API (list of dicts)
        self.display_rows = []    # rows shown on current page

        # build UI
        self.build_ui()
        # initial fetch
        self.fetch_and_render()

    # -------------------------
    # UI construction
    # -------------------------
    def build_ui(self):
        # Header
        header = tk.Frame(self, bg="#1BC6B4", height=90)
        header.pack(fill="x", pady=(0, 20))
        
        # Title with icon
        title_frame = tk.Frame(header, bg="#1BC6B4")
        title_frame.pack(side="left", padx=30, fill="y")
        
        tk.Label(
            title_frame, 
            text="📊",
            font=("Arial", 28),
            fg="white", 
            bg="#1BC6B4"
        ).pack(side="left")
        
        tk.Label(
            title_frame,
            text="History & Analytics",
            font=("Montserrat", 28, "bold"),
            fg="white",
            bg="#1BC6B4"
        ).pack(side="left", padx=(10, 0))
        
        # Back button
        back_btn = tk.Button(
            header,
            text="← Back to Home",
            font=("Montserrat", 11, "bold"),
            bg="#3AC7F1",
            fg="white",
            activebackground="#32B4DB",
            bd=0,
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2",
            command=self.go_back_callback
        )
        back_btn.pack(side="right", padx=30)

        # Main container
        main_container = tk.Frame(self, bg="white")
        main_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Control Panel
        control_panel = tk.Frame(main_container, bg="#F7F9FC", relief=tk.RAISED, bd=1)
        control_panel.pack(fill="x", pady=(0, 20))
        
        # Mode selection with icons
        mode_frame = tk.Frame(control_panel, bg="#F7F9FC", padx=15, pady=10)
        mode_frame.pack(side="left", fill="y")
        
        tk.Label(
            mode_frame,
            text="📅 View Mode:",
            font=("Montserrat", 11, "bold"),
            bg="#F7F9FC",
            fg="#2C3E50"
        ).pack(side="left", padx=(0, 10))
        
        tk.Radiobutton(
            mode_frame, 
            text="📅 Monthly", 
            variable=self.selected_summary, 
            value="Monthly", 
            command=self.on_mode_change, 
            bg="#F7F9FC",
            font=("Montserrat", 10),
            activebackground="#F7F9FC"
        ).pack(side="left", padx=(0, 15))
        
        tk.Radiobutton(
            mode_frame, 
            text="📊 Yearly", 
            variable=self.selected_summary, 
            value="Yearly", 
            command=self.on_mode_change, 
            bg="#F7F9FC",
            font=("Montserrat", 10),
            activebackground="#F7F9FC"
        ).pack(side="left")

        # Filter frame
        filter_frame = tk.Frame(control_panel, bg="#F7F9FC", padx=15, pady=10)
        filter_frame.pack(side="left", fill="y")
        
        tk.Label(
            filter_frame,
            text="🗓️ Month:",
            font=("Montserrat", 11),
            bg="#F7F9FC",
            fg="#2C3E50"
        ).pack(side="left", padx=(0, 5))
        
        self.month_combo = ttk.Combobox(
            filter_frame, 
            values=self.MONTH_OPTIONS, 
            textvariable=self.selected_month, 
            state="readonly", 
            width=14,
            font=("Montserrat", 10)
        )
        self.month_combo.pack(side="left", padx=(0, 15))
        self.month_combo.bind("<<ComboboxSelected>>", lambda e: self.on_input_change())
        
        tk.Label(
            filter_frame,
            text="📅 Year:",
            font=("Montserrat", 11),
            bg="#F7F9FC",
            fg="#2C3E50"
        ).pack(side="left", padx=(0, 5))
        
        self.year_combo = ttk.Combobox(
            filter_frame, 
            values=self.YEAR_OPTIONS, 
            textvariable=self.selected_year, 
            state="readonly", 
            width=8,
            font=("Montserrat", 10)
        )
        self.year_combo.pack(side="left")
        self.year_combo.bind("<<ComboboxSelected>>", lambda e: self.on_input_change())

        # Action buttons frame
        action_frame = tk.Frame(control_panel, bg="#F7F9FC", padx=15, pady=10)
        action_frame.pack(side="right")
        
        # Fetch button
        fetch_btn = tk.Button(
            action_frame,
            text="🔍 Fetch Data",
            bg="#3498DB",
            fg="white",
            font=("Montserrat", 10, "bold"),
            padx=15,
            pady=6,
            relief=tk.RAISED,
            bd=2,
            command=self.fetch_and_render
        )
        fetch_btn.pack(side="left", padx=(0, 10))

        # Export buttons
        export_menu = tk.Menubutton(
            action_frame,
            text="📤 Export",
            bg="#2ECC71",
            fg="white",
            font=("Montserrat", 10, "bold"),
            padx=15,
            pady=6,
            relief=tk.RAISED,
            bd=2,
            direction="below"
        )
        export_menu.pack(side="left", padx=(0, 10))
        
        export_menu.menu = tk.Menu(export_menu, tearoff=0)
        export_menu["menu"] = export_menu.menu
        export_menu.menu.add_command(label="📊 Excel (.xlsx)", command=self.export_excel)
        export_menu.menu.add_command(label="📄 PDF Report", command=self.save_pdf)

        # Page size selector
        tk.Label(
            action_frame,
            text="📄 Rows/page:",
            font=("Montserrat", 10),
            bg="#F7F9FC",
            fg="#2C3E50"
        ).pack(side="left", padx=(0, 5))
        
        page_size_menu = ttk.Combobox(
            action_frame, 
            textvariable=self.page_size, 
            values=[6, 8, 10, 12, 24], 
            width=4, 
            state="readonly",
            font=("Montserrat", 10)
        )
        page_size_menu.pack(side="left")
        page_size_menu.bind("<<ComboboxSelected>>", lambda e: self.on_page_size_change())

        # Main content area
        content_frame = tk.Frame(main_container, bg="white")
        content_frame.pack(fill="both", expand=True)

        # Left side - Table (70% width)
        table_container = tk.Frame(content_frame, bg="white", relief=tk.SOLID, bd=1)
        table_container.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Table header
        table_header = tk.Frame(table_container, bg="#3498DB", height=40)
        table_header.pack(fill="x")
        
        tk.Label(
            table_header,
            text="📋 Test Results History",
            font=("Montserrat", 14, "bold"),
            fg="white",
            bg="#3498DB"
        ).pack(side="left", padx=15)

        # Scrollable table area
        table_inner = tk.Frame(table_container, bg="white")
        table_inner.pack(fill="both", expand=True, padx=1, pady=1)

        # Create canvas with scrollbar
        self.table_canvas = tk.Canvas(table_inner, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(table_inner, orient="vertical", command=self.table_canvas.yview)
        self.scrollable_frame = tk.Frame(self.table_canvas, bg="white")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.table_canvas.configure(scrollregion=self.table_canvas.bbox("all"))
        )

        self.table_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.table_canvas.configure(yscrollcommand=scrollbar.set)

        # Pack canvas and scrollbar
        self.table_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bind mousewheel for scrolling
        self.table_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Right side - Chart (30% width)
        chart_container = tk.Frame(content_frame, bg="white", relief=tk.SOLID, bd=1, width=350)
        chart_container.pack(side="right", fill="both", expand=False)
        chart_container.pack_propagate(False)

        # Chart header
        chart_header = tk.Frame(chart_container, bg="#9B59B6", height=40)
        chart_header.pack(fill="x")
        
        tk.Label(
            chart_header,
            text="📈 Analytics Chart",
            font=("Montserrat", 14, "bold"),
            fg="white",
            bg="#9B59B6"
        ).pack(side="left", padx=15)

        # Chart area
        chart_inner = tk.Frame(chart_container, bg="white")
        chart_inner.pack(fill="both", expand=True, padx=10, pady=10)

        self.fig = plt.Figure(figsize=(5, 4), dpi=80, facecolor='white')
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_inner)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Chart controls
        chart_controls = tk.Frame(chart_container, bg="white", pady=10)
        chart_controls.pack(fill="x", padx=10)
        
        refresh_btn = tk.Button(
            chart_controls,
            text="🔄 Refresh Chart",
            bg="#FF9800",
            fg="white",
            font=("Montserrat", 10, "bold"),
            padx=15,
            pady=6,
            relief=tk.RAISED,
            bd=2,
            command=self.render_chart
        )
        refresh_btn.pack()

        # Pagination controls at bottom
        pagination_frame = tk.Frame(main_container, bg="white", pady=10)
        pagination_frame.pack(fill="x")

        prev_btn = tk.Button(
            pagination_frame,
            text="◀ Previous",
            bg="#95A5A6",
            fg="white",
            font=("Montserrat", 10, "bold"),
            padx=15,
            pady=6,
            relief=tk.RAISED,
            bd=2,
            command=self.prev_page
        )
        prev_btn.pack(side="left", padx=(0, 10))

        next_btn = tk.Button(
            pagination_frame,
            text="Next ▶",
            bg="#95A5A6",
            fg="white",
            font=("Montserrat", 10, "bold"),
            padx=15,
            pady=6,
            relief=tk.RAISED,
            bd=2,
            command=self.next_page
        )
        next_btn.pack(side="left")

        self.page_info_lbl = tk.Label(
            pagination_frame,
            text="Page 0 of 0",
            font=("Montserrat", 11, "bold"),
            bg="white",
            fg="#2C3E50"
        )
        self.page_info_lbl.pack(side="left", padx=20)

        # Status bar at bottom
        status_bar = tk.Frame(self, bg="#2C3E50", height=30)
        status_bar.pack(side="bottom", fill="x")
        
        self.status_label = tk.Label(
            status_bar,
            text="Ready",
            font=("Montserrat", 9),
            fg="#95A5A6",
            bg="#2C3E50"
        )
        self.status_label.pack(side="left", padx=20)

        # initial UI state
        self.on_mode_change()

    def _on_mousewheel(self, event):
        """Handle mousewheel scrolling for table"""
        self.table_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    # -------------------------
    # Input change handlers
    # -------------------------
    def on_mode_change(self):
        mode = self.selected_summary.get()
        if mode == "Monthly":
            self.month_combo.config(state="readonly")
            self.year_combo.config(state="readonly")
        else:
            # Yearly only
            self.month_combo.config(state="disabled")
            self.year_combo.config(state="readonly")
        
        self.update_status(f"Mode changed to {mode}")

    def on_input_change(self):
        self.current_page = 1
        self.update_status("Filters updated")

    def on_page_size_change(self):
        self.current_page = 1
        self.render_table()
        self.update_status(f"Page size changed to {self.page_size.get()}")

    def update_status(self, message):
        """Update status bar message"""
        self.status_label.config(text=message)
        # Clear after 3 seconds
        self.after(3000, lambda: self.status_label.config(text="Ready"))

    # -------------------------
    # Data fetch & parse
    # -------------------------
    def fetch_and_render(self):
        mode = self.selected_summary.get()
        params = {"mode": mode, "year": self.selected_year.get()}
        if mode == "Monthly":
            params["month"] = self.selected_month.get()

        self.update_status("Fetching data from server...")

        try:
            url = API_BASE_URL.rstrip("/") + HISTORY_ENDPOINT
            resp = requests.get(url, params=params, timeout=8)
            resp.raise_for_status()
            payload = resp.json()
            # parse into our canonical rows
            rows = self.parse_api_response(payload, mode)
            self.data = rows
            self.current_page = 1
            self.render_table()
            self.render_chart()
            self.update_status(f"Successfully fetched {len(rows)} records")
            messagebox.showinfo("Success", f"Fetched {len(rows)} rows from server")
        except requests.RequestException as e:
            self.update_status("Failed to fetch data")
            messagebox.showerror("API Error", f"Failed to fetch data:\n{e}")
            # fallback: show empty months
            if self.selected_summary.get() == "Monthly":
                self.data = [empty_month_row(m) for m in self.MONTH_OPTIONS]
            else:
                self.data = [empty_month_row(m) for m in self.MONTH_OPTIONS]
            self.render_table()
            self.render_chart()

    def parse_api_response(self, payload, mode):
        """
        Convert API payload into list of dicts with keys:
          month (JANUARY..DECEMBER), positive, negative, high_time, low_time
        """
        if not isinstance(payload, list):
            if isinstance(payload, dict) and "data" in payload:
                payload = payload["data"]
            else:
                raise ValueError("Unexpected API format (expected list)")

        canonical = []
        for item in payload:
            month = item.get("month") or item.get("name") or item.get("month_name") or ""
            if isinstance(month, int):
                month = self.MONTH_OPTIONS[month-1] if 1 <= month <= 12 else ""
            month = month.upper() if isinstance(month, str) else str(month)

            row = {
                "month": month or "",
                "positive": int(item.get("positive") or item.get("pos") or item.get("no_pos") or 0),
                "negative": int(item.get("negative") or item.get("neg") or item.get("no_neg") or 0),
                "high_time": item.get("high_time") or item.get("highTime") or item.get("peak") or "",
                "low_time": item.get("low_time") or item.get("lowTime") or item.get("off_peak") or ""
            }
            canonical.append(row)

        by_month = {r["month"].upper(): r for r in canonical if r.get("month")}
        full_list = []
        for m in self.MONTH_OPTIONS:
            if m in by_month:
                full_list.append(by_month[m])
            else:
                full_list.append(empty_month_row(m))
        return full_list

    # -------------------------
    # Table rendering & pagination
    # -------------------------
    def render_table(self):
        # Clear previous rows
        for w in self.scrollable_frame.winfo_children():
            w.destroy()

        # Create table headers
        header_frame = tk.Frame(self.scrollable_frame, bg="#3498DB")
        header_frame.pack(fill="x", pady=(0, 2))

        headers = ["Month", "Positive Tests", "Negative Tests", "Peak Time", "Off-Peak Time"]
        for i, h in enumerate(headers):
            lbl = tk.Label(
                header_frame,
                text=h,
                font=("Montserrat", 11, "bold"),
                fg="white",
                bg="#3498DB",
                width=20,
                height=2,
                relief=tk.FLAT
            )
            if i < len(headers) - 1:
                lbl.pack(side="left", padx=1, fill="x", expand=True)
            else:
                lbl.pack(side="left", padx=1, fill="x", expand=True)

        total = len(self.data)
        size = int(self.page_size.get())
        total_pages = max(1, math.ceil(total / size))
        if self.current_page > total_pages:
            self.current_page = total_pages

        start = (self.current_page - 1) * size
        end = start + size
        page_rows = self.data[start:end]

        # Create alternating row colors
        colors = ["#FFFFFF", "#F7F9FC"]
        
        for idx, row in enumerate(page_rows):
            row_color = colors[idx % 2]
            row_frame = tk.Frame(self.scrollable_frame, bg=row_color, height=35)
            row_frame.pack(fill="x", pady=1)
            row_frame.pack_propagate(False)

            # Month
            month_label = tk.Label(
                row_frame,
                text=row["month"],
                font=("Montserrat", 10),
                bg=row_color,
                fg="#2C3E50",
                width=20,
                anchor="w",
                padx=10
            )
            month_label.pack(side="left", fill="both", expand=True)

            # Positive
            pos_label = tk.Label(
                row_frame,
                text=str(row["positive"]),
                font=("Montserrat", 10, "bold"),
                bg=row_color,
                fg="#27AE60",  # Green for positive
                width=20,
                anchor="center"
            )
            pos_label.pack(side="left", fill="both", expand=True)

            # Negative
            neg_label = tk.Label(
                row_frame,
                text=str(row["negative"]),
                font=("Montserrat", 10, "bold"),
                bg=row_color,
                fg="#E74C3C",  # Red for negative
                width=20,
                anchor="center"
            )
            neg_label.pack(side="left", fill="both", expand=True)

            # High time
            high_label = tk.Label(
                row_frame,
                text=row.get("high_time", "N/A"),
                font=("Montserrat", 10),
                bg=row_color,
                fg="#2C3E50",
                width=20,
                anchor="center"
            )
            high_label.pack(side="left", fill="both", expand=True)

            # Low time
            low_label = tk.Label(
                row_frame,
                text=row.get("low_time", "N/A"),
                font=("Montserrat", 10),
                bg=row_color,
                fg="#2C3E50",
                width=20,
                anchor="center"
            )
            low_label.pack(side="left", fill="both", expand=True)

        self.page_info_lbl.config(text=f"Page {self.current_page} of {total_pages}")
        self.update_status(f"Displaying {len(page_rows)} of {total} records")

    def next_page(self):
        total = len(self.data)
        size = int(self.page_size.get())
        total_pages = max(1, math.ceil(total / size))
        if self.current_page < total_pages:
            self.current_page += 1
            self.render_table()

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.render_table()

    # -------------------------
    # Chart rendering
    # -------------------------
    def render_chart(self):
        if not self.data:
            return

        months = [row["month"][:3] for row in self.data]  # First 3 letters
        positives = [row["positive"] for row in self.data]
        negatives = [row["negative"] for row in self.data]

        self.ax.clear()
        
        # Use bars for better visualization
        x = range(len(months))
        width = 0.35
        
        self.ax.bar([i - width/2 for i in x], positives, width, label='Positive', color='#27AE60')
        self.ax.bar([i + width/2 for i in x], negatives, width, label='Negative', color='#E74C3C')
        
        self.ax.set_xlabel("Month", fontweight='bold')
        self.ax.set_ylabel("Number of Tests", fontweight='bold')
        self.ax.set_title(f"Monthly Test Results - {self.selected_year.get()}", fontweight='bold', pad=20)
        self.ax.set_xticks(x)
        self.ax.set_xticklabels(months)
        self.ax.legend()
        self.ax.grid(True, alpha=0.3)

        # Add value labels on top of bars
        for i, v in enumerate(positives):
            self.ax.text(i - width/2, v + 0.5, str(v), ha='center', va='bottom', fontsize=9)
        for i, v in enumerate(negatives):
            self.ax.text(i + width/2, v + 0.5, str(v), ha='center', va='bottom', fontsize=9)

        self.fig.tight_layout()
        self.canvas.draw()
        self.update_status("Chart updated")

    # -------------------------
    # Exports
    # -------------------------
    def export_excel(self):
        if not self.data:
            messagebox.showwarning("No Data", "No data to export")
            return

        df = pd.DataFrame(self.data)
        default_name = f"history_{self.selected_year.get()}_{self.selected_month.get() if self.selected_summary.get()=='Monthly' else 'yearly'}.xlsx"
        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx", 
            initialfile=default_name,
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            df.to_excel(path, index=False)
            self.update_status(f"Excel exported to {os.path.basename(path)}")
            messagebox.showinfo("Exported", f"Excel saved to {path}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to save Excel:\n{e}")

    def save_pdf(self):
        if not self.data:
            messagebox.showwarning("No Data", "No data to export")
            return

        default_name = f"history_{self.selected_year.get()}_{self.selected_month.get() if self.selected_summary.get()=='Monthly' else 'yearly'}.pdf"
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf", 
            initialfile=default_name,
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if not path:
            return

        try:
            # Save chart to temporary image
            tmpfile = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
            chart_buf = tmpfile.name
            self.fig.savefig(chart_buf, dpi=150, bbox_inches='tight')
            tmpfile.close()

            # Create PDF
            c = canvas.Canvas(path, pagesize=landscape(A4))
            width, height = landscape(A4)

            # Title
            c.setFont("Helvetica-Bold", 20)
            c.drawString(50, height - 50, "I.V.D - History Report")
            
            # Subtitle
            c.setFont("Helvetica", 12)
            mode = self.selected_summary.get()
            subtitle = f"Mode: {mode} | Year: {self.selected_year.get()}"
            if mode == "Monthly":
                subtitle += f" | Month: {self.selected_month.get()}"
            c.drawString(50, height - 75, subtitle)
            
            # Date
            c.setFont("Helvetica-Oblique", 10)
            c.drawString(50, height - 95, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

            # Chart
            img = ImageReader(chart_buf)
            c.drawImage(img, width - 350, height - 300, width=300, height=250)

            # Table
            x_start = 50
            y_start = height - 150
            row_height = 20

            # Table headers
            c.setFont("Helvetica-Bold", 11)
            headers = ["Month", "+ve", "-ve", "Peak Time", "Off-Peak"]
            for i, h in enumerate(headers):
                c.drawString(x_start + i * 100, y_start, h)
            
            # Table rows
            c.setFont("Helvetica", 10)
            for idx, row in enumerate(self.data[:12]):  # First 12 months
                y = y_start - ((idx + 1) * row_height)
                if y < 50:
                    c.showPage()
                    y = height - 50
                c.drawString(x_start + 0 * 100, y, row["month"])
                c.drawString(x_start + 1 * 100, y, str(row["positive"]))
                c.drawString(x_start + 2 * 100, y, str(row["negative"]))
                c.drawString(x_start + 3 * 100, y, row.get("high_time", "N/A"))
                c.drawString(x_start + 4 * 100, y, row.get("low_time", "N/A"))

            # Footer
            c.setFont("Helvetica-Oblique", 9)
            c.drawString(50, 30, "I.V.D System - Clinical Diagnostics")
            c.drawString(width - 150, 30, f"Page 1")

            c.save()
            os.unlink(chart_buf)
            
            self.update_status(f"PDF exported to {os.path.basename(path)}")
            messagebox.showinfo("Saved", f"PDF saved to {path}")

        except Exception as e:
            messagebox.showerror("PDF Error", f"Failed to create PDF:\n{e}")

    # -------------------------
    # Clean up
    # -------------------------
    def destroy(self):
        """Clean up resources before destroying"""
        plt.close(self.fig)
        super().destroy()
    # In HistoryScreen's go_back method
    def go_back(self):
        """Go back to home menu"""
        self.destroy()  # Destroy HistoryScreen
        if self.go_back_callback:
           self.go_back_callback()  # This will call go_back_home()
# # -----------------------------
# # Simple demo runner (if run directly)
# # -----------------------------
# if __name__ == "__main__":
#     def go_back():
#         print("Back pressed - demo")
#         root.destroy()

#     root = tk.Tk()
#     root.title("I.V.D History")
#     root.geometry("1200x800")
#     HistoryScreen(root, go_back)
#     root.mainloop()