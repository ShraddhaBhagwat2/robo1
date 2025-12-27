# In your Stock.py file

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import datetime
import json
import requests

class IVDStockPage(tk.Frame):
    def __init__(self, root, go_back_callback=None):
        super().__init__(root)
        self.root = root
        self.go_back_callback = go_back_callback
        self.configure(bg='#F7F9FC')  # Light background
        
        # Color scheme that matches your app
        self.COLORS = {
            'primary': '#1BC6B4',      # Teal
            'secondary': '#3AC7F1',    # Light Blue
            'accent': '#2E8B57',       # Sea Green
            'danger': '#E74C3C',       # Soft Red
            'warning': '#F39C12',      # Orange
            'success': '#27AE60',      # Green
            'light': '#F7F9FC',        # Light Gray
            'white': '#FFFFFF',
            'dark': '#2C3E50',         # Dark Gray
            'gray': '#95A5A6'          # Medium Gray
        }
        
        self.create_widgets()
        self.load_sample_data()
        self.pack(fill='both', expand=True)
        
    def create_widgets(self):
        # Main container with subtle shadow effect
        main_container = tk.Frame(self, bg=self.COLORS['light'])
        main_container.pack(fill='both', expand=True, padx=2, pady=2)
        
        # Header Section
        header = tk.Frame(main_container, bg=self.COLORS['primary'], height=80)
        header.pack(fill=tk.X, pady=(0, 20))
        
        # Title with better typography
        title_frame = tk.Frame(header, bg=self.COLORS['primary'])
        title_frame.pack(side=tk.LEFT, padx=30)
        
        title_label = tk.Label(
            title_frame, 
            text="I.V.D",
            font=("Montserrat", 32, "bold"),
            fg=self.COLORS['white'], 
            bg=self.COLORS['primary']
        )
        title_label.pack(anchor='w')
        
        subtitle_label = tk.Label(
            title_frame,
            text="Stock Management",
            font=("Montserrat", 14),
            fg=self.COLORS['white'],
            bg=self.COLORS['primary']
        )
        subtitle_label.pack(anchor='w')
        
        # Right side header content
        header_right = tk.Frame(header, bg=self.COLORS['primary'])
        header_right.pack(side=tk.RIGHT, padx=30)
        
        # Date display
        date_str = datetime.now().strftime('%B %d, %Y')
        date_label = tk.Label(
            header_right,
            text=date_str,
            font=("Montserrat", 12),
            fg=self.COLORS['white'],
            bg=self.COLORS['primary']
        )
        date_label.pack(anchor='e')
        
        # Back Button with better styling
        if self.go_back_callback:
            back_btn = tk.Button(
                header_right,
                text="← Back to Menu",
                font=("Montserrat", 11, "bold"),
                bg=self.COLORS['secondary'],
                fg=self.COLORS['white'],
                activebackground=self.COLORS['accent'],
                activeforeground=self.COLORS['white'],
                bd=0,
                relief=tk.FLAT,
                padx=20,
                pady=8,
                cursor='hand2',
                command=self.go_back
            )
            back_btn.pack(anchor='e', pady=(10, 0))
        
        # Main content container with card-like appearance
        content_card = tk.Frame(
            main_container, 
            bg=self.COLORS['white'],
            relief=tk.RAISED,
            bd=1
        )
        content_card.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Stock Details Section
        details_header = tk.Frame(content_card, bg=self.COLORS['white'], height=60)
        details_header.pack(fill='x', padx=30, pady=(20, 10))
        
        details_label = tk.Label(
            details_header,
            text="Stock Details",
            font=('Montserrat', 18, 'bold'),
            bg=self.COLORS['white'],
            fg=self.COLORS['dark']
        )
        details_label.pack(side='left')
        
        # Create Table
        self.create_table(content_card)
        
        # Average Consumption Section with better layout
        avg_section = tk.Frame(content_card, bg=self.COLORS['white'])
        avg_section.pack(fill='x', padx=30, pady=20)
        
        avg_label = tk.Label(
            avg_section,
            text="Average consumption per month:",
            font=('Montserrat', 13),
            bg=self.COLORS['white'],
            fg=self.COLORS['dark']
        )
        avg_label.pack(side='left')
        
        # Styled Entry with placeholder
        entry_frame = tk.Frame(avg_section, bg=self.COLORS['white'])
        entry_frame.pack(side='left', padx=15)
        
        self.avg_var = tk.StringVar()
        self.avg_entry = tk.Entry(
            entry_frame,
            textvariable=self.avg_var,
            font=('Montserrat', 12),
            width=18,
            justify='center',
            relief=tk.SOLID,
            bd=1,
            bg=self.COLORS['light'],
            fg=self.COLORS['dark'],
            insertbackground=self.COLORS['primary']
        )
        self.avg_entry.pack()
        
        # Add hint/unit label
        unit_label = tk.Label(
            avg_section,
            text="tests/month",
            font=('Montserrat', 10),
            bg=self.COLORS['white'],
            fg=self.COLORS['gray']
        )
        unit_label.pack(side='left', padx=5)
        
        # Buttons Section with improved layout
        button_section = tk.Frame(content_card, bg=self.COLORS['white'])
        button_section.pack(fill='x', padx=30, pady=(0, 30))
        
        # Action buttons frame
        action_buttons = tk.Frame(button_section, bg=self.COLORS['white'])
        action_buttons.pack(side='left')
        
        # Button definitions with consistent styling
      # Button definitions
        button_definitions = [
            (" Scan QR", self.COLORS['primary'], self.open_scan_popup), # <--- THIS IS MISSING IN YOUR FILE
            (" Save Data", self.COLORS['success'], self.save_data),
            (" Load Data", self.COLORS['secondary'], self.load_data),
            (" Calculate Totals", self.COLORS['warning'], self.calculate_totals),
            (" Clear All", self.COLORS['danger'], self.clear_data)
        ]
        
        for text, color, command in button_definitions:
            btn = tk.Button(
                action_buttons,
                text=text,
                command=command,
                font=('Montserrat', 11, 'bold'),
                bg=color,
                fg=self.COLORS['white'],
                activebackground=color,
                activeforeground=self.COLORS['white'],
                padx=20,
                pady=10,
                relief=tk.FLAT,
                cursor='hand2',
                bd=0
            )
            btn.pack(side='left', padx=5)
            # Bind hover effects
            btn.bind('<Enter>', lambda e, b=btn, c=color: 
                    self.on_button_hover(b, c, True))
            btn.bind('<Leave>', lambda e, b=btn, c=color: 
                    self.on_button_hover(b, c, False))
        
        # Summary frame on right side
        summary_frame = tk.Frame(button_section, bg=self.COLORS['white'])
        summary_frame.pack(side='right')
        
        # Total items summary
        self.total_items_var = tk.StringVar(value="Total Items: 0")
        total_label = tk.Label(
            summary_frame,
            textvariable=self.total_items_var,
            font=('Montserrat', 11),
            bg=self.COLORS['white'],
            fg=self.COLORS['dark']
        )
        total_label.pack(anchor='e')
        
        # Update summary
        self.update_summary()
        
    def create_table(self, parent):
        # Create frame for treeview with subtle border
        table_frame = tk.Frame(
            parent, 
            bg=self.COLORS['light'],
            relief=tk.SOLID,
            bd=1
        )
        table_frame.pack(fill='both', expand=True, padx=30, pady=(0, 20))
        
        # Create custom style for treeview
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure Treeview style
        style.configure(
            "Custom.Treeview",
            background=self.COLORS['white'],
            foreground=self.COLORS['dark'],
            rowheight=40,
            fieldbackground=self.COLORS['white'],
            bordercolor=self.COLORS['light'],
            borderwidth=1,
            font=('Montserrat', 11)
        )
        
        style.configure(
            "Custom.Treeview.Heading",
            font=('Montserrat', 12, 'bold'),
            background=self.COLORS['primary'],
            foreground=self.COLORS['white'],
            relief='flat',
            borderwidth=0
        )
        
        style.map(
            "Custom.Treeview.Heading",
            background=[('active', self.COLORS['secondary'])]
        )
        
        # Configure row colors
        style.map(
            "Custom.Treeview",
            background=[('selected', self.COLORS['secondary'] + '80')],  # 80 = 50% opacity
            foreground=[('selected', self.COLORS['white'])]
        )
        
        columns = ('sr_no', 'unopened', 'opened', 'total')
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='headings',
            height=7,
            selectmode='extended',
            style="Custom.Treeview"
        )
        
        # Define headings with center alignment
        headings = [
            ('Sr No.', 80),
            ('No of unopened packs', 180),
            ('No of opened tests', 180),
            ('Total', 120)
        ]
        
        for i, (text, width) in enumerate(headings):
            self.tree.heading(columns[i], text=text, anchor='center')
            self.tree.column(columns[i], width=width, anchor='center', minwidth=width)
        
        # Tag configuration for alternating row colors
        self.tree.tag_configure('oddrow', background=self.COLORS['light'])
        self.tree.tag_configure('evenrow', background=self.COLORS['white'])
        
        # Add scrollbars
        v_scrollbar = ttk.Scrollbar(
            table_frame, 
            orient='vertical', 
            command=self.tree.yview
        )
        h_scrollbar = ttk.Scrollbar(
            table_frame, 
            orient='horizontal', 
            command=self.tree.xview
        )
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout for table and scrollbars
        self.tree.grid(row=0, column=0, sticky='nsew', padx=1, pady=1)
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        # Configure grid weights
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Insert empty rows with alternating colors
        for i in range(1, 8):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.tree.insert('', 'end', values=(i, '', '', ''), tags=(tag,))
        
        # Bind events
        self.tree.bind('<Double-1>', self.on_double_click)
        self.tree.bind('<KeyRelease>', self.on_table_change)
        
        # Store entry widgets for editing
        self.entry_widgets = {}
        
    def on_button_hover(self, button, color, hover):
        """Handle button hover effects"""
        if hover:
            # Slightly darken color on hover
            r, g, b = self.hex_to_rgb(color)
            r = max(0, r - 20)
            g = max(0, g - 20)
            b = max(0, b - 20)
            hover_color = f'#{r:02x}{g:02x}{b:02x}'
            button.config(bg=hover_color)
        else:
            button.config(bg=color)
    
    def hex_to_rgb(self, hex_color):
        """Convert hex color to RGB tuple"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def on_double_click(self, event):
        """Handle double-click for editing cells"""
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            item = self.tree.identify_row(event.y)
            column = self.tree.identify_column(event.x)
            col_index = int(column.replace('#', '')) - 1
            
            # Skip Sr No column (not editable)
            if col_index == 0:
                return
                
            values = self.tree.item(item, 'values')
            current_value = values[col_index] if col_index < len(values) else ''
            
            x, y, width, height = self.tree.bbox(item, column)
            
            # Create entry widget for editing
            entry = tk.Entry(
                self.tree, 
                font=('Montserrat', 11),
                bg=self.COLORS['white'],
                fg=self.COLORS['dark'],
                relief=tk.SOLID,
                bd=1,
                justify='center'
            )
            entry.place(x=x, y=y, width=width, height=height)
            entry.insert(0, current_value)
            entry.select_range(0, tk.END)
            entry.focus()
            
            self.entry_widgets[item] = (entry, item, col_index)
            
            # Bind events
            entry.bind('<Return>', lambda e, i=item: self.save_edit(i))
            entry.bind('<FocusOut>', lambda e, i=item: self.save_edit(i))
            entry.bind('<Escape>', lambda e, i=item: self.cancel_edit(i))
    
    def save_edit(self, item):
        """Save edited cell value"""
        if item in self.entry_widgets:
            entry, item, col_index = self.entry_widgets[item]
            new_value = entry.get()
            
            values = list(self.tree.item(item, 'values'))
            values[col_index] = new_value
            self.tree.item(item, values=values)
            
            entry.destroy()
            del self.entry_widgets[item]
            
            if col_index in [1, 2]:
                self.calculate_row_total(item)
                self.update_summary()
    
    def cancel_edit(self, item):
        """Cancel editing"""
        if item in self.entry_widgets:
            entry, _, _ = self.entry_widgets[item]
            entry.destroy()
            del self.entry_widgets[item]
    
    def on_table_change(self, event):
        """Handle table changes"""
        self.update_summary()
    
    def calculate_row_total(self, item):
        """Calculate total for a specific row"""
        values = list(self.tree.item(item, 'values'))
        
        try:
            unopened = int(values[1]) if values[1] != '' else 0
            opened = int(values[2]) if values[2] != '' else 0
            total = unopened + opened
            values[3] = str(total)
        except:
            values[3] = '0'
            
        self.tree.item(item, values=values)
    
    def update_summary(self):
        """Update summary information"""
        total_items = 0
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            total = values[3] if values[3] != '' else '0'
            total_items += int(total)
        
        self.total_items_var.set(f"Total Items: {total_items}")
    
    def calculate_totals(self):
        """Calculate totals for all rows"""
        for item in self.tree.get_children():
            self.calculate_row_total(item)
        self.update_summary()
        messagebox.showinfo(
            "Success", 
            "All totals calculated!", 
            parent=self
        )
    
    def clear_data(self):
        """Clear all data from the table"""
        if messagebox.askyesno(
            "Confirm Clear",
            "Are you sure you want to clear all data?",
            parent=self
        ):
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Reinsert rows with alternating colors
            for i in range(1, 8):
                tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                self.tree.insert('', 'end', values=(i, '', '', ''), tags=(tag,))
            
            self.avg_var.set("")
            self.update_summary()
            messagebox.showinfo(
                "Cleared", 
                "All data has been cleared.", 
                parent=self
            )
    
    def save_data(self):
        """Save current stock data to file"""
        data = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "items": [],
            "average_consumption": self.avg_var.get()
        }
        
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            item_data = {
                "sr_no": values[0],
                "unopened_packs": values[1] or "0",
                "opened_tests": values[2] or "0",
                "total": values[3] or "0"
            }
            data["items"].append(item_data)
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[
                ("JSON Files", "*.json"),
                ("CSV Files", "*.csv"),
                ("All Files", "*.*")
            ],
            title="Save Stock Data",
            initialfile=f"stock_data_{datetime.now().strftime('%Y%m%d')}"
        )
        
        if filename:
            try:
                with open(filename, 'w') as f:
                    json.dump(data, f, indent=4)
                messagebox.showinfo(
                    "Success", 
                    f"Data saved successfully to:\n{filename}",
                    parent=self
                )
            except Exception as e:
                messagebox.showerror(
                    "Error", 
                    f"Failed to save data: {str(e)}",
                    parent=self
                )
    
    def load_data(self):
        """Load stock data from file"""
        filename = filedialog.askopenfilename(
            filetypes=[
                ("JSON Files", "*.json"),
                ("CSV Files", "*.csv"),
                ("All Files", "*.*")
            ],
            title="Load Stock Data"
        )
        
        if filename:
            try:
                with open(filename, 'r') as f:
                    data = json.load(f)
                
                # Clear existing data
                for item in self.tree.get_children():
                    self.tree.delete(item)
                
                # Load items
                for i, item_data in enumerate(data.get("items", [])):
                    tag = 'evenrow' if (i + 1) % 2 == 0 else 'oddrow'
                    values = (
                        item_data.get("sr_no", str(i + 1)),
                        item_data.get("unopened_packs", ""),
                        item_data.get("opened_tests", ""),
                        item_data.get("total", "")
                    )
                    self.tree.insert('', 'end', values=values, tags=(tag,))
                
                # Load average consumption
                self.avg_var.set(data.get("average_consumption", ""))
                
                self.update_summary()
                messagebox.showinfo(
                    "Success", 
                    f"Data loaded successfully from:\n{filename}",
                    parent=self
                )
                
            except Exception as e:
                messagebox.showerror(
                    "Error", 
                    f"Failed to load data: {str(e)}",
                    parent=self
                )
    
    def load_sample_data(self):
        """Load sample data for testing"""
        sample_data = [
            (1, "50", "25", "75"),
            (2, "30", "15", "45"),
            (3, "40", "20", "60"),
            (4, "35", "18", "53"),
            (5, "45", "22", "67"),
            (6, "55", "28", "83"),
            (7, "60", "30", "90")
        ]
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for i, data in enumerate(sample_data):
            tag = 'evenrow' if (i + 1) % 2 == 0 else 'oddrow'
            self.tree.insert('', 'end', values=data, tags=(tag,))
        
        self.avg_var.set("1200")
        self.update_summary()
    
    def go_back(self):
        """Go back to home menu"""
        self.destroy()
        if self.go_back_callback:
            self.go_back_callback()
    # ---------------------------------------------------------
    # PASTE THESE FUNCTIONS AT THE BOTTOM OF YOUR CLASS
    # ---------------------------------------------------------

    def open_scan_popup(self):
        """Open a popup to simulate scanning a QR code"""
        # Open an input dialog (This acts as your "Scanner")
        qr_code = simpledialog.askstring(
            "Scan QR", 
            "Scan the QR Code now:\n(Or type manually: D0002-BATCH001-PACK1)",
            parent=self
        )
        
        if qr_code:
            self.process_scan(qr_code)

    def process_scan(self, qr_string):
        """Send the scanned string to the backend"""
        try:
            # Call your Local Backend API
            response = requests.post(
                "http://127.0.0.1:8001/ops/scan-qr", 
                params={"qr_string": qr_string}
            )
            
            if response.status_code == 200:
                data = response.json()
                added = data.get("added_tests", 0)
                new_total = data.get("total_items", 0)
                
                messagebox.showinfo(
                    "✅ Scan Successful", 
                    f"Successfully validated!\n\n"
                    f"➕ Added Stock: {added} tests\n"
                    f"📦 Total Packs: {new_total}"
                )
                
                # Update the summary label
                self.update_summary()
                
            else:
                # Backend rejected it (e.g. Duplicate or Invalid)
                error_detail = response.json().get("detail", "Unknown Error")
                messagebox.showerror("❌ Scan Failed", f"Error: {error_detail}")
                
        except Exception as e:
            messagebox.showerror("Connection Error", f"Could not talk to Backend.\nIs 'main.py' running?\n\n{e}")