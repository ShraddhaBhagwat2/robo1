import tkinter as tk
from tkinter import messagebox
from tkinter import ttk  # <--- IMPORTED FOR DROPDOWNS
import requests

from .base_screen import Screen
from .machine_ready import MachineReady

API_BASE = "http://127.0.0.1:8000"
Local_api = "http://127.0.0.1:8001"

# --- HARDCODED DATA ---
# india_data.py

INDIA_DATA = {
    "Andhra Pradesh": [
        "Visakhapatnam", "Vijayawada", "Guntur", "Nellore", "Kurnool", "Rajahmundry", 
        "Tirupati", "Kakinada", "Kadapa", "Anantapur", "Vizianagaram", "Eluru", 
        "Ongole", "Nandyal", "Machilipatnam", "Adoni", "Tenali", "Proddatur", "Chittoor"
    ],
    "Arunachal Pradesh": [
        "Itanagar", "Tawang", "Pasighat", "Ziro", "Bomdila", "Roing", "Tezu", "Naharlagun"
    ],
    "Assam": [
        "Guwahati", "Silchar", "Dibrugarh", "Jorhat", "Nagaon", "Tinsukia", "Tezpur", 
        "Bongaigaon", "Diphu", "Dhubri", "North Lakhimpur", "Karimganj", "Goalpara"
    ],
    "Bihar": [
        "Patna", "Gaya", "Bhagalpur", "Muzaffarpur", "Purnia", "Darbhanga", "Bihar Sharif", 
        "Arrah", "Begusarai", "Katihar", "Munger", "Chhapra", "Danapur", "Saharsa", "Hajipur", 
        "Sasaram", "Dehri", "Siwan", "Motihari", "Nawada", "Bagaha", "Buxar", "Kishanganj"
    ],
    "Chhattisgarh": [
        "Raipur", "Bhilai", "Bilaspur", "Korba", "Rajnandgaon", "Raigarh", "Jagdalpur", 
        "Ambikapur", "Dhamtari", "Chirmiri", "Bhatapara", "Durg"
    ],
    "Goa": [
        "Panaji", "Vasco da Gama", "Margao", "Mapusa", "Ponda", "Bicholim", "Curchorem"
    ],
    "Gujarat": [
        "Ahmedabad", "Surat", "Vadodara", "Rajkot", "Bhavnagar", "Jamnagar", "Junagadh", 
        "Gandhinagar", "Gandhidham", "Anand", "Navsari", "Morbi", "Nadiad", "Surendranagar", 
        "Bharuch", "Mehsana", "Bhuj", "Porbandar", "Palanpur", "Valsad", "Vapi", "Gondal", 
        "Veraval", "Godhra", "Patan"
    ],
    "Haryana": [
        "Faridabad", "Gurugram", "Panipat", "Ambala", "Yamunanagar", "Rohtak", "Hisar", 
        "Karnal", "Sonipat", "Panchkula", "Bhiwani", "Sirsa", "Bahadurgarh", "Jind", 
        "Thanesar", "Kaithal", "Rewari", "Palwal"
    ],
    "Himachal Pradesh": [
        "Shimla", "Dharamshala", "Solan", "Mandi", "Palampur", "Baddi", "Nahan", 
        "Paonta Sahib", "Sundarnagar", "Chamba", "Una", "Kullu", "Hamirpur", "Bilaspur"
    ],
    "Jharkhand": [
        "Jamshedpur", "Dhanbad", "Ranchi", "Bokaro Steel City", "Deoghar", "Phusro", 
        "Hazaribagh", "Giridih", "Ramgarh", "Medininagar", "Chirkunda"
    ],
    "Karnataka": [
        "Bengaluru", "Mysuru", "Hubballi-Dharwad", "Mangaluru", "Belagavi", "Kalaburagi", 
        "Davanagere", "Ballari", "Vijayapura", "Shivamogga", "Tumakuru", "Raichur", 
        "Bidar", "Hospet", "Gadag-Betigeri", "Robertsonpet", "Hassan", "Bhadravati", 
        "Chitradurga", "Udupi", "Kolar", "Mandya", "Chikkamagaluru"
    ],
    "Kerala": [
        "Thiruvananthapuram", "Kochi", "Kozhikode", "Kollam", "Thrissur", "Alappuzha", 
        "Palakkad", "Malappuram", "Manjeri", "Thalassery", "Ponnani", "Vatakara", 
        "Kanhangad", "Payyanur", "Koyilandy"
    ],
    "Madhya Pradesh": [
        "Indore", "Bhopal", "Jabalpur", "Gwalior", "Ujjain", "Sagar", "Dewas", "Satna", 
        "Ratlam", "Rewa", "Murwara", "Singrauli", "Burhanpur", "Khandwa", "Bhind", 
        "Chhindwara", "Guna", "Shivpuri", "Vidisha", "Chhatarpur", "Damoh", "Mandsaur"
    ],
    "Maharashtra": [
        "Mumbai", "Pune", "Nagpur", "Thane", "Pimpri-Chinchwad", "Nashik", "Kalyan-Dombivali", 
        "Vasai-Virar", "Aurangabad", "Navi Mumbai", "Solapur", "Mira-Bhayandar", "Bhiwandi", 
        "Jalgaon", "Amravati", "Nanded", "Kolhapur", "Akola", "Ulhasnagar", "Sangli-Miraj-Kupwad", 
        "Malegaon", "Jalna", "Latur", "Dhule", "Ahmednagar", "Chandrapur", "Parbhani", 
        "Ichalkaranji", "Ambarnath", "Bhusawal", "Panvel", "Beed", "Gondia", "Satara", 
        "Yavatmal", "Achalpur"
    ],
    "Manipur": [
        "Imphal", "Thoubal", "Kakching", "Lilong", "Mayang Imphal", "Bishnupur", "Churachandpur"
    ],
    "Meghalaya": [
        "Shillong", "Tura", "Jowai", "Nongpoh", "Williamnagar", "Baghmara"
    ],
    "Mizoram": [
        "Aizawl", "Lunglei", "Saiha", "Champhai", "Kolasib", "Serchhip"
    ],
    "Nagaland": [
        "Dimapur", "Kohima", "Mokokchung", "Tuensang", "Wokha", "Zunheboto"
    ],
    "Odisha": [
        "Bhubaneswar", "Cuttack", "Rourkela", "Berhampur", "Sambalpur", "Puri", "Balasore", 
        "Bhadrak", "Baripada", "Jharsuguda", "Jeypore", "Bargarh", "Rayagada"
    ],
    "Punjab": [
        "Ludhiana", "Amritsar", "Jalandhar", "Patiala", "Bathinda", "Hoshiarpur", "Mohali", 
        "Batala", "Pathankot", "Moga", "Abohar", "Malerkotla", "Khanna", "Phagwara", 
        "Muktsar", "Barnala", "Rajpura", "Firozpur", "Kapurthala"
    ],
    "Rajasthan": [
        "Jaipur", "Jodhpur", "Kota", "Bikaner", "Ajmer", "Udaipur", "Bhilwara", "Alwar", 
        "Bharatpur", "Sri Ganganagar", "Sikar", "Pali", "Tonk", "Kishangarh", "Beawar", 
        "Hanumangarh", "Dholpur", "Sawai Madhopur", "Churu", "Gangapur", "Jhunjhunu", 
        "Baran", "Chittorgarh", "Makrana", "Nagaur", "Banswara"
    ],
    "Sikkim": [
        "Gangtok", "Namchi", "Gyalshing", "Mangan", "Singtam", "Rangpo"
    ],
    "Tamil Nadu": [
        "Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Tiruppur", "Salem", 
        "Erode", "Tirunelveli", "Vellore", "Thoothukkudi", "Dindigul", "Thanjavur", 
        "Ranipet", "Sivakasi", "Karur", "Udhagamandalam", "Hosur", "Nagercoil", 
        "Kanchipuram", "Kumarapalayam", "Karaikudi", "Neyveli", "Cuddalore", "Kumbakonam", 
        "Tiruvannamalai", "Pollachi"
    ],
    "Telangana": [
        "Hyderabad", "Warangal", "Nizamabad", "Khammam", "Karimnagar", "Ramagundam", 
        "Mahbubnagar", "Nalgonda", "Adilabad", "Suryapet", "Miryalaguda", "Jagtial", 
        "Mancherial", "Kothagudem"
    ],
    "Tripura": [
        "Agartala", "Dharmanagar", "Udaipur", "Kailasahar", "Bishalgarh", "Teliamura", 
        "Khowai", "Belonia"
    ],
    "Uttar Pradesh": [
        "Lucknow", "Kanpur", "Ghaziabad", "Agra", "Meerut", "Varanasi", "Prayagraj", 
        "Bareilly", "Aligarh", "Moradabad", "Saharanpur", "Gorakhpur", "Noida", "Firozabad", 
        "Jhansi", "Muzaffarnagar", "Mathura", "Ayodhya", "Rampur", "Shahjahanpur", 
        "Farrukhabad", "Maunath Bhanjan", "Hapur", "Etawah", "Mirzapur", "Bulandshahr", 
        "Sambhal", "Amroha", "Hardoi", "Fatehpur", "Raebareli", "Orai", "Sitapur", 
        "Bahraich", "Modinagar", "Unnao", "Jaunpur"
    ],
    "Uttarakhand": [
        "Dehradun", "Haridwar", "Roorkee", "Haldwani", "Rudrapur", "Kashipur", "Rishikesh", 
        "Nainital", "Srinagar", "Pithoragarh", "Ramnagar", "Kichha", "Manglaur"
    ],
    "West Bengal": [
        "Kolkata", "Howrah", "Asansol", "Siliguri", "Durgapur", "Bardhaman", "Malda", 
        "Baharampur", "Habra", "Kharagpur", "Shantipur", "Dankuni", "Dhulian", "Ranaghat", 
        "Haldia", "Raiganj", "Krishnanagar", "Nabadwip", "Midnapore", "Balurghat", 
        "Basirhat", "Bankura", "Chakdaha", "Darjeeling", "Alipurduar", "Purulia", 
        "Jangipur", "Bangaon", "Cooch Behar"
    ],
    "Andaman and Nicobar Islands": ["Port Blair"],
    "Chandigarh": ["Chandigarh"],
    "Dadra and Nagar Haveli and Daman and Diu": ["Daman", "Diu", "Silvassa"],
    "Delhi": ["New Delhi", "Delhi", "Narela", "Bawana", "Alipur"],
    "Jammu and Kashmir": ["Srinagar", "Jammu", "Anantnag", "Baramulla", "Kathua", "Sopore", "Udhampur"],
    "Ladakh": ["Leh", "Kargil"],
    "Lakshadweep": ["Kavaratti", "Minicoy"],
    "Puducherry": ["Puducherry", "Karaikal", "Mahe", "Yanam"]
}

class InstallationForm(Screen):
    def __init__(self, root):
        super().__init__(root)

        self.dist_name = tk.StringVar()
        self.dist_code = tk.StringVar()
        self.dist_otp = tk.StringVar()

        self.user_name = tk.StringVar()
        
        # We will reuse these variables for Country, State, City
        self.user_country = tk.StringVar() # Was addr1
        self.user_state = tk.StringVar()   # Was addr2
        self.user_city = tk.StringVar()    # Was addr3
        
        self.user_addr4 = tk.StringVar() # Not used in UI?
        self.user_pin = tk.StringVar()
        self.user_mobile = tk.StringVar()
        self.user_email = tk.StringVar()

        self.build()

    # --- NEW HELPER FOR DROPDOWNS ---
    def dropdown_field(self, parent, label, var, values=[], state="readonly", bind_cmd=None):
        txt = label + " *"
        tk.Label(
            parent, text=txt,
            font=("Montserrat", 12), bg="white",
            anchor="w"
        ).pack(fill=tk.X, pady=(10, 2))

        cb = ttk.Combobox(
            parent, textvariable=var, values=values, state=state,
            font=("Montserrat", 12)
        )
        cb.pack(fill=tk.X, ipady=6, padx=2, pady=(0, 10))
        
        if bind_cmd:
            cb.bind("<<ComboboxSelected>>", bind_cmd)
        
        return cb

    def field(self, parent, label, var, required=True, state="normal"):
        txt = label + (" *" if required else "")
        tk.Label(
            parent, text=txt,
            font=("Montserrat", 12), bg="white",
            anchor="w"
        ).pack(fill=tk.X, pady=(10, 2))

        entry = tk.Entry(
            parent, font=("Montserrat", 12),
            textvariable=var,
            state=state,
            relief=tk.FLAT,
            bd=1,
            highlightthickness=1,
            highlightbackground="#B9C4D0"
        )
        entry.pack(fill=tk.X, ipady=6, padx=2, pady=(0, 10))
        return entry

    def build(self):
        header = tk.Frame(self.frame, bg="#1BC6B4", height=80)
        header.pack(fill=tk.X)
        tk.Label(
            header, text="I.V.D",
            font=("Montserrat", 36, "bold"),
            fg="white", bg="#1BC6B4"
        ).pack(side=tk.LEFT, padx=30)

        container = tk.Frame(self.frame, bg="#F7F9FC")
        container.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)

        left_card = tk.Frame(container, bg="white", bd=0, relief=tk.FLAT)
        left_card.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=20)

        tk.Label(
            left_card, text="Distributor Details",
            bg="#D2FBF5", fg="#222",
            font=("Montserrat", 16, "bold")
        ).pack(fill=tk.X, pady=(0, 20))

        self.field(left_card, "Distributor Name", self.dist_name)
        self.field(left_card, "Distributor Code", self.dist_code)

        tk.Button(
            left_card, text="Get OTP",
            bg="#3AC7F1", fg="white",
            font=("Montserrat", 12, "bold"),
            command=self.get_otp,
            bd=0, relief=tk.FLAT,
            height=2
        ).pack(fill=tk.X, pady=10)

        self.field(left_card, "Enter OTP", self.dist_otp)

        tk.Button(
            left_card, text="Verify OTP",
            bg="#3AC7F1", fg="white",
            font=("Montserrat", 12, "bold"),
            command=self.verify_otp,
            bd=0, relief=tk.FLAT,
            height=2
        ).pack(fill=tk.X)

        tk.Button(
            left_card, text="Submit Distributor",
            bg="#1BC6B4", fg="white",
            font=("Montserrat", 14, "bold"),
            command=self.submit_distributor,
            bd=0, relief=tk.FLAT,
            height=2
        ).pack(fill=tk.X, pady=20)

        # User Panel Logic
        self.user_panel = tk.Frame(container, bg="white", bd=0, relief=tk.FLAT)
        self.user_panel.pack_forget()

        tk.Label(
            self.user_panel, text="User Details",
            bg="#D2FBF5", fg="#222",
            font=("Montserrat", 16, "bold")
        ).pack(fill=tk.X, pady=(0, 0))

        canvas_frame = tk.Frame(self.user_panel, bg="white")
        canvas_frame.pack(expand=True, fill=tk.BOTH, padx=0, pady=(10, 0))

        self.user_canvas = tk.Canvas(canvas_frame, bg="white", highlightthickness=0)
        self.user_scrollbar = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.user_canvas.yview)
        self.user_canvas.configure(yscrollcommand=self.user_scrollbar.set)

        self.user_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.user_canvas.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)

        self.user_scrollable = tk.Frame(self.user_canvas, bg="white")
        self.user_canvas.create_window((0, 0), window=self.user_scrollable, anchor='nw')

        def _on_user_config(event):
            self.user_canvas.configure(scrollregion=self.user_canvas.bbox('all'))

        self.user_scrollable.bind('<Configure>', _on_user_config)

        # --- LOGIC FOR DROPDOWNS ---
        def on_country_change(event):
            # Only India is supported, so we just populate states
            if self.user_country.get() == "India":
                state_cb['values'] = list(INDIA_DATA.keys())
                self.user_state.set('') # Reset State
                self.user_city.set('')  # Reset City
                city_cb['values'] = []

        def on_state_change(event):
            selected_state = self.user_state.get()
            if selected_state in INDIA_DATA:
                cities = INDIA_DATA[selected_state]
                city_cb['values'] = cities
                self.user_city.set('') # Reset City

        # --- FIELDS ---
        # Username
        self.field(self.user_scrollable, "Username", self.user_name, state="disabled")

        # 1. Country Dropdown (Replaces Address Line 1)
        self.country_cb = self.dropdown_field(
            self.user_scrollable, "Country", self.user_country, 
            values=["India"], state="disabled", bind_cmd=on_country_change
        )
        
        # 2. State Dropdown (Replaces Address Line 2)
        state_cb = self.dropdown_field(
            self.user_scrollable, "State", self.user_state, 
            values=[], state="disabled", bind_cmd=on_state_change
        )

        # 3. City Dropdown (Replaces Address Line 3)
        city_cb = self.dropdown_field(
            self.user_scrollable, "City", self.user_city, 
            values=[], state="disabled"
        )

        # Other Fields
        self.field(self.user_scrollable, "Pincode (6 digits)", self.user_pin, state="disabled")
        self.field(self.user_scrollable, "Mobile (10 digits)", self.user_mobile, state="disabled")
        self.field(self.user_scrollable, "Email", self.user_email, state="disabled")

        # Keep track of widgets to enable/disable them later
        # We store the *widgets* (Entries/Comboboxes) in this list
        self.user_entries = [
            self.user_scrollable.winfo_children()[1], # Username Entry
            self.country_cb,
            state_cb,
            city_cb,
            self.user_scrollable.winfo_children()[9], # Pin
            self.user_scrollable.winfo_children()[11], # Mobile
            self.user_scrollable.winfo_children()[13]  # Email
        ]
        # Note: Indexing by winfo_children can be brittle if you add more labels. 
        # A safer way in your `verify_otp` or `show_user_form` is to just config them directly by name if saved as self.xxx

        self.user_btn_container = tk.Frame(self.user_panel, bg="white")
        self.user_btn_container.pack(side=tk.BOTTOM, fill=tk.X, pady=10, padx=10)

        self.user_submit_btn = tk.Button(
            self.user_btn_container, text="Submit User",
            bg="#1BC6B4", fg="white",
            font=("Montserrat", 14, "bold"),
            bd=0, relief=tk.FLAT, state="disabled",
            command=self.submit_user
        )
        self.user_submit_btn.pack(fill=tk.X)

    def get_otp(self):
        name = self.dist_name.get().strip()
        code = self.dist_code.get().strip()

        if not name or not code:
            messagebox.showwarning("Missing", "Enter Name & Code.")
            return

        try:
            r = requests.post(
                f"{API_BASE}/otp/generate-otp",
                json={"name": name, "code": code}
            )
            if r.status_code == 200:
                messagebox.showinfo("OTP Sent", "OTP sent to distributor email.")
            else:
                messagebox.showerror("Error", r.json().get("detail"))
        except Exception as e:
            messagebox.showerror("Network Error", str(e))

    def verify_otp(self):
        code = self.dist_code.get().strip()
        otp = self.dist_otp.get().strip()

        if len(otp) != 6:
            messagebox.showwarning("Invalid", "OTP must be 6 digits.")
            return

        try:
            r = requests.post(
                f"{API_BASE}/otp/verify-post",
                json={"code": code, "otp": otp}
            )
            if r.status_code == 200:
                messagebox.showinfo("Verified", "OTP Verified Successfully!")
                self.show_user_form()
            else:
                messagebox.showerror("Error", r.json().get("detail"))

        except Exception as e:
            messagebox.showerror("Network Error", str(e))

    def show_user_form(self):
        self.user_panel.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH, padx=20)
        
        # Iterate over widgets to enable them
        # Since user_entries list might be tricky with winfo_children logic, 
        # let's just enable all children of the scrollable frame that are input widgets
        for widget in self.user_scrollable.winfo_children():
            if isinstance(widget, (tk.Entry, ttk.Combobox)):
                widget.config(state="normal")
                # For combobox specifically, we usually want "readonly" so they can't type garbage
                if isinstance(widget, ttk.Combobox):
                    widget.config(state="readonly")

        try:
            self.user_submit_btn.config(state="normal")
            self.user_panel.update_idletasks()
            if hasattr(self, 'user_canvas'):
                self.user_canvas.yview_moveto(0)
                self.user_canvas.configure(scrollregion=self.user_canvas.bbox('all'))
        except Exception:
            self.user_submit_btn.config(state="normal")

    def submit_distributor(self):
        if not self.dist_name.get() or not self.dist_code.get() or not self.dist_otp.get():
            messagebox.showwarning("Missing", "Complete Distributor section first.")
            return
        messagebox.showinfo("Saved", "Distributor Details Accepted.")

    def submit_user(self):
        # Validate
        if not self.user_name.get() or not self.user_mobile.get():
           messagebox.showwarning("Missing", "Please fill user details.")
           return

        # ==============================
        # 1. API CALL TO SAVE USER DATA
        # ==============================
        try:
            # Map the new variables to the payload keys
            payload = {
                "name": self.user_name.get(),
                "address1": self.user_country.get(), # Mapped Country
                "address2": self.user_state.get(),   # Mapped State
                "address3": self.user_city.get(),    # Mapped City
                "address4": "",
                "pin": self.user_pin.get(),
                "mobile": self.user_mobile.get(),
                "email": self.user_email.get(),
                "code": self.dist_code.get()
            }

            r = requests.post(f"{API_BASE}/labs/crt", json=payload)

            if r.status_code != 200:
               messagebox.showerror("Error", r.json().get("detail", "Server error"))
               return

        except Exception as e:
            messagebox.showerror("Network Error", str(e))
            return

        # ==============================
        # 2. SAVE LOCAL ACTIVATION
        # ==============================
        try:
            activation_payload={
                "machine_id":"Machine001",
                "dist_name":self.dist_name.get(),
                "dist_code":self.dist_code.get()
            }
            r=requests.post(
                f"{Local_api}/activation/activate",
                json=activation_payload
            )
            if r.status_code!=200:
                messagebox.showerror("Activation Error",r.json().get("detail","Local activation failed"))
                return
        except Exception as e:
            messagebox.showerror("Local Server Error",str(e))

        messagebox.showinfo("Success", "User Details Saved!")

        self.destroy()
        MachineReady(self.root)