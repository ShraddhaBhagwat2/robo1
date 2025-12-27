import tkinter as tk
from tkinter import font
import time

class CommunicationPage:
    def __init__(self, root, go_back_callback=None):
        self.root = root
        self.go_back_callback = go_back_callback

        self.root.title("I.V.D Communication Page")
        self.root.configure(bg="white")
        self.root.geometry("800x450")

        # Header
        header = tk.Frame(self.root, bg="#55D6E4", height=60)
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(0)

        tk.Label(
            header,
            text="I.V.D",
            bg="#55D6E4",
            fg="white",
            font=("Montserrat", 24, "bold")
        ).pack(side=tk.LEFT, padx=20)

        self.time_label = tk.Label(
            header,
            bg="#55D6E4",
            fg="black",
            font=("Montserrat", 10, "bold")
        )
        self.time_label.pack(side=tk.RIGHT, padx=20)
        self.update_time()

        # Title
        tk.Label(
            self.root,
            text="Communication Page",
            font=("Courier New", 22, "bold"),
            bg="white"
        ).pack(pady=(40, 20))

        # Main content frame
        content = tk.Frame(self.root, bg="white")
        content.pack(pady=10)

        # Timeline Selection
        timeline_frame = tk.Frame(content, bg="white")
        timeline_frame.grid(row=0, column=0, padx=40)

        tk.Label(
            timeline_frame,
            text="Timeline Selection",
            font=("Montserrat", 13, "bold"),
            bg="white"
        ).pack(anchor="w", pady=(0, 10))

        self.timeline_var = tk.StringVar(value="Morning to Morning")
        self._timeline_canvases = []

        def make_timeline_option(text, value):
            f = tk.Frame(timeline_frame, bg="white")
            f.pack(anchor="w", pady=8)

            c = tk.Canvas(f, width=36, height=36, bg="white", highlightthickness=0)
            c.create_oval(2, 2, 34, 34, outline="#000000", width=2)
            dot = c.create_oval(13, 13, 23, 23, fill="#000000", outline="", state="hidden")
            c.pack(side=tk.LEFT)

            lbl = tk.Label(f, text=text, font=("Montserrat", 11), bg="white")
            lbl.pack(side=tk.LEFT, padx=12)

            def on_click(event=None):
                self.timeline_var.set(value)
                self._update_timeline_selection()

            c.bind("<Button-1>", on_click)
            lbl.bind("<Button-1>", on_click)

            self._timeline_canvases.append((c, dot))

        make_timeline_option("Morning to Morning", "Morning to Morning")
        make_timeline_option("Upto 12 Midnight", "Upto 12 Midnight")
        self._update_timeline_selection()

        # Protocol Selection
        protocol_frame = tk.Frame(content, bg="white")
        protocol_frame.grid(row=0, column=1, padx=40)

        tk.Label(
            protocol_frame,
            text="Protocol",
            font=("Montserrat", 13, "bold"),
            bg="white"
        ).pack(anchor="w", pady=(0, 10))

        self.protocol_var = tk.StringVar(value="IVD ASTM")
        self._protocol_canvases = []

        def make_protocol_option(text, value):
            f = tk.Frame(protocol_frame, bg="white")
            f.pack(anchor="w", pady=8)

            c = tk.Canvas(f, width=36, height=36, bg="white", highlightthickness=0)
            c.create_oval(2, 2, 34, 34, outline="#000000", width=2)
            dot = c.create_oval(13, 13, 23, 23, fill="#000000", outline="", state="hidden")
            c.pack(side=tk.LEFT)

            lbl = tk.Label(f, text=text, font=("Montserrat", 11), bg="white")
            lbl.pack(side=tk.LEFT, padx=12)

            def on_click(event=None):
                self.protocol_var.set(value)
                self._update_protocol_selection()

            c.bind("<Button-1>", on_click)
            lbl.bind("<Button-1>", on_click)

            self._protocol_canvases.append((c, dot))

        make_protocol_option("IVD ASTM", "IVD ASTM")
        make_protocol_option("IVD HL7", "IVD HL7")
        self._update_protocol_selection()

        # Wait Button
        tk.Button(
            self.root,
            text="Wait For Request",
            font=("Montserrat", 13, "bold"),
            bg="#A6E6F5",
            fg="white",
            bd=0,
            width=22,
            height=2
        ).pack(pady=30)

        # Back Arrow
        back_canvas = tk.Canvas(self.root, width=84, height=84, bg="white", highlightthickness=0)
        back_canvas.place(relx=0.915, rely=0.82)

        back_canvas.create_oval(2, 2, 82, 82, fill="#55D6E4", outline="")
        back_canvas.create_text(42, 44, text="←", fill="white", font=("Montserrat", 28, "bold"))

        back_canvas.bind("<Button-1>", lambda e: self.go_back())

    def _update_timeline_selection(self):
        for idx, (canvas, dot) in enumerate(self._timeline_canvases):
            val = "Morning to Morning" if idx == 0 else "Upto 12 Midnight"
            canvas.itemconfigure(dot, state="normal" if self.timeline_var.get() == val else "hidden")

    def _update_protocol_selection(self):
        for idx, (canvas, dot) in enumerate(self._protocol_canvases):
            val = "IVD ASTM" if idx == 0 else "IVD HL7"
            canvas.itemconfigure(dot, state="normal" if self.protocol_var.get() == val else "hidden")

    def update_time(self):
        try:
            if not getattr(self, "time_label", None):
                return
            # If the label was destroyed (page switched), stop updating
            if not self.time_label.winfo_exists():
                return
            self.time_label.config(text=time.strftime("%I:%M:%S %p"))
            self.root.after(1000, self.update_time)
        except tk.TclError:
            # Widget no longer exists or Tk was destroyed; stop the loop
            return

    def go_back(self):
        if self.go_back_callback:
            self.go_back_callback()
