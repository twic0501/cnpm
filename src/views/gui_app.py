import customtkinter as ctk
from tkinter import messagebox, simpledialog
from tkcalendar import DateEntry
from src.controllers.auth_controller import AuthController
from src.controllers.booking_controller import BookingController
from src.controllers.admin_controller import AdminController
from src.views.styles import *
from src.utils.image_loader import load_local_image
import datetime
import random 

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

class NoizeeGui(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Noizee Hotel & Resort System")
        self.geometry("1280x850")
        self.configure(fg_color=COLOR_BG)
        
        self.auth_ctrl = AuthController()
        self.book_ctrl = BookingController()
        self.admin_ctrl = AdminController()
        
        self.search_check_in_date = datetime.date.today()
        self.search_check_out_date = datetime.date.today() + datetime.timedelta(days=1)
        self.search_class = ctk.StringVar(value="All Classes")
        self.use_date_filter = ctk.BooleanVar(value=False)
        
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True)
        
        self.show_login_screen()

    def clear_screen(self):
        for widget in self.main_container.winfo_children(): widget.destroy()

    def create_date_picker(self, parent, default_date=None):
        cal = DateEntry(parent, width=12, background=COLOR_PRIMARY,
                        foreground='white', borderwidth=2,
                        date_pattern='y-mm-dd', font=("Arial", 12))
        if default_date: cal.set_date(default_date)
        return cal

    # ========================================================
    # 1. LOGIN
    # ========================================================
    def show_login_screen(self):
        self.clear_screen()
        ctk.CTkButton(self.main_container, text="← Guest View", fg_color="transparent", text_color=COLOR_TEXT, command=self.show_home_screen).place(x=20, y=20)
        card = ctk.CTkFrame(self.main_container, fg_color="white", width=400); card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="LOGIN", font=FONT_H1, text_color=COLOR_PRIMARY).pack(pady=20)
        
        e_m = ctk.CTkEntry(card, placeholder_text="Email", width=300, height=40); e_m.pack(pady=10)
        e_p = ctk.CTkEntry(card, placeholder_text="Pass", show="*", width=300, height=40); e_p.pack(pady=10)
        ctk.CTkButton(card, text="Forgot Password?", fg_color="transparent", text_color=COLOR_SECONDARY, font=("Arial", 12), hover=False, command=self.show_forgot_password).pack(anchor="e", padx=50)

        def handle_login():
            success, msg = self.auth_ctrl.login(e_m.get(), e_p.get())
            if success:
                role = self.auth_ctrl.current_user.role
                if role == 'Admin': self.show_admin_dashboard()
                elif role == 'Staff': self.show_staff_dashboard()
                else: self.show_home_screen()
            else: messagebox.showerror("Login Failed", msg)

        ctk.CTkButton(card, text="LOGIN", width=300, height=45, fg_color=COLOR_PRIMARY, command=handle_login).pack(pady=20)
        ctk.CTkButton(card, text="Create Account", fg_color="transparent", text_color="gray", command=self.show_register_screen).pack(pady=10)

    # ========================================================
    # 2. HOME SCREEN
    # ========================================================
    def show_home_screen(self):
        self.clear_screen()
        user = self.auth_ctrl.current_user
        if user and user.role == 'Admin': self.show_admin_dashboard(); return
        if user and user.role == 'Staff': self.show_staff_dashboard(); return

        nav = ctk.CTkFrame(self.main_container, height=70, fg_color=COLOR_WHITE, corner_radius=0)
        nav.pack(fill="x", side="top")
        ctk.CTkLabel(nav, text="NOIZEE HOTEL", font=FONT_H1, text_color=COLOR_PRIMARY).pack(side="left", padx=40)
        
        if user:
            ctk.CTkButton(nav, text="Sign Out", fg_color="transparent", text_color=COLOR_RED, width=80, command=self.logout_action).pack(side="right", padx=10)
            ctk.CTkButton(nav, text=f"👤 {user.full_name}", fg_color="transparent", text_color=COLOR_TEXT, font=FONT_BTN, command=self.show_profile_screen).pack(side="right", padx=5)
        else:
            ctk.CTkButton(nav, text="Register", fg_color=COLOR_PRIMARY, font=FONT_BTN, width=100, command=self.show_register_screen).pack(side="right", padx=20)
            ctk.CTkButton(nav, text="Login", fg_color="transparent", text_color=COLOR_TEXT, width=80, command=self.show_login_screen).pack(side="right")

        content = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent")
        content.pack(fill="both", expand=True)
        
        banner_con = ctk.CTkFrame(content, fg_color="transparent"); banner_con.pack(fill="x", padx=40, pady=20)
        img = load_local_image("banner.jpg", size=(1200, 300))
        if img: ctk.CTkLabel(banner_con, text="", image=img, corner_radius=10).pack()
        
        search_frame = ctk.CTkFrame(banner_con, fg_color="white", height=80, corner_radius=15)
        search_frame.place(relx=0.5, rely=0.85, anchor="center", relwidth=0.85)
        
        chk_date = ctk.CTkCheckBox(search_frame, text="Filter Date", variable=self.use_date_filter, command=self.toggle_date_inputs, width=60)
        chk_date.place(relx=0.02, rely=0.35)

        ctk.CTkLabel(search_frame, text="Check-in:", font=("Arial", 11), text_color="gray").place(relx=0.15, rely=0.2)
        self.home_cal_in = self.create_date_picker(search_frame, self.search_check_in_date); self.home_cal_in.place(relx=0.15, rely=0.5)
        ctk.CTkLabel(search_frame, text="Check-out:", font=("Arial", 11), text_color="gray").place(relx=0.35, rely=0.2)
        self.home_cal_out = self.create_date_picker(search_frame, self.search_check_out_date); self.home_cal_out.place(relx=0.35, rely=0.5)
        self.toggle_date_inputs()

        ctk.CTkLabel(search_frame, text="Class", font=("Arial", 11), text_color="gray").place(relx=0.55, rely=0.2)
        ctk.CTkComboBox(search_frame, values=["All Classes", "Standard", "Deluxe", "Suite"], variable=self.search_class).place(relx=0.55, rely=0.5, relwidth=0.2)
        ctk.CTkButton(search_frame, text="SEARCH", fg_color=COLOR_PRIMARY, font=FONT_BTN, command=self.perform_search).place(relx=0.8, rely=0.3, relwidth=0.15, relheight=0.4)

        d_in_arg = str(self.search_check_in_date) if self.use_date_filter.get() else None
        d_out_arg = str(self.search_check_out_date) if self.use_date_filter.get() else None
        
        rooms = self.book_ctrl.search_rooms(check_in=d_in_arg, check_out=d_out_arg, room_class=self.search_class.get())
        title_txt = f"Available Rooms ({len(rooms)})"
        if self.use_date_filter.get(): title_txt += f" | {d_in_arg} ➝ {d_out_arg}"
        ctk.CTkLabel(content, text=title_txt, font=FONT_H1, text_color=COLOR_TEXT).pack(pady=(40, 10), anchor="w", padx=40)
        
        grid = ctk.CTkFrame(content, fg_color="transparent"); grid.pack(fill="both", padx=40, pady=10)
        if not rooms: ctk.CTkLabel(grid, text="No rooms found.", font=("Arial", 16)).pack(pady=50)

        for i, r in enumerate(rooms):
            card = ctk.CTkFrame(grid, fg_color="white", corner_radius=15)
            card.grid(row=i//3, column=i%3, padx=15, pady=15, sticky="nsew")
            try: img_idx = (int(r['Room_Num'])%6) or 6
            except: img_idx = 1
            img_obj = load_local_image(f"room-{img_idx}.jpg", size=(340, 200))
            if img_obj: ctk.CTkLabel(card, text="", image=img_obj, corner_radius=15).pack(pady=10, padx=10)
            
            ctk.CTkLabel(card, text=r['Type_Name'].upper(), font=("Arial", 10, "bold"), text_color="gray").pack(anchor="w", padx=20)
            ctk.CTkLabel(card, text=f"PHÒNG {r['Room_Num']}", font=FONT_H2, text_color=COLOR_TEXT).pack(anchor="w", padx=20)
            ctk.CTkLabel(card, text=f"{int(r['Overnight_price']):,} VND", font=FONT_H2, text_color=COLOR_PRIMARY).pack(anchor="w", padx=20, pady=5)
            ctk.CTkButton(card, text="VIEW DETAIL & BOOK", fg_color=COLOR_PRIMARY, font=FONT_BTN, height=40, command=lambda x=r['Room_Num']: self.show_room_detail(x)).pack(fill="x", padx=20, pady=20)
        grid.grid_columnconfigure((0,1,2), weight=1)

    def toggle_date_inputs(self):
        state = "normal" if self.use_date_filter.get() else "disabled"
        self.home_cal_in.configure(state=state); self.home_cal_out.configure(state=state)

    def perform_search(self):
        if self.use_date_filter.get():
            in_d, out_d = self.home_cal_in.get_date(), self.home_cal_out.get_date()
            if in_d < datetime.date.today(): messagebox.showerror("Error", "Check-in date invalid!"); return
            if out_d <= in_d: messagebox.showerror("Error", "Check-out must be after Check-in."); return
            self.search_check_in_date = in_d; self.search_check_out_date = out_d
        self.show_home_screen()

    def logout_action(self): self.auth_ctrl.logout(); self.show_login_screen()

    # ========================================================
    # 3. ROOM DETAIL
    # ========================================================
    def show_room_detail(self, room_num):
        self.clear_screen()
        d = self.book_ctrl.get_room_detail(room_num)
        nav = ctk.CTkFrame(self.main_container, height=50, fg_color="transparent"); nav.pack(fill="x", padx=40, pady=10)
        ctk.CTkButton(nav, text="← Back", fg_color="transparent", text_color="black", command=self.show_home_screen).pack(side="left")
        
        c = ctk.CTkFrame(self.main_container, fg_color="white"); c.pack(fill="both", expand=True, padx=40, pady=(0,40))
        c.grid_columnconfigure(0, weight=6); c.grid_columnconfigure(1, weight=4)
        
        try: idx = (int(room_num)%6) or 6
        except: idx=1
        img = load_local_image(f"room-{idx}.jpg", size=(700,500))
        if img: ctk.CTkLabel(c, text="", image=img).grid(row=0, column=0, padx=20, pady=20)
        
        info = ctk.CTkFrame(c, fg_color="transparent"); info.grid(row=0, column=1, padx=30, pady=40, sticky="ns")
        ctk.CTkLabel(info, text=f"PHÒNG {d['Room_Num']}", font=("Arial", 36, "bold")).pack(anchor="w")
        ctk.CTkLabel(info, text=f"{int(d['Overnight_price']):,} VND / Night", font=("Arial", 32, "bold"), text_color=COLOR_PRIMARY).pack(anchor="w", pady=10)
        ctk.CTkLabel(info, text=d['Description'], wraplength=350, justify="left").pack(anchor="w", pady=20)
        
        box = ctk.CTkFrame(info, fg_color="#f0f9ff", border_width=1, border_color="#bae6fd", corner_radius=15); box.pack(fill="x", pady=20, ipady=15, ipadx=15)
        if self.auth_ctrl.current_user:
            ctk.CTkLabel(box, text="Confirm Dates", font=("Arial", 16, "bold")).pack(pady=(0,15))
            df = ctk.CTkFrame(box, fg_color="transparent"); df.pack()
            ctk.CTkLabel(df, text="Check-in:").grid(row=0, column=0, padx=5)
            cal_in = self.create_date_picker(df, self.search_check_in_date); cal_in.grid(row=1, column=0, padx=5)
            ctk.CTkLabel(df, text="Check-out:").grid(row=0, column=1, padx=5)
            cal_out = self.create_date_picker(df, self.search_check_out_date); cal_out.grid(row=1, column=1, padx=5)
            
            def pre_book():
                din, dout = cal_in.get_date(), cal_out.get_date()
                if din < datetime.date.today(): messagebox.showerror("Error", "Invalid Check-in"); return
                if dout <= din: messagebox.showerror("Error", "Invalid Check-out"); return
                self.show_confirm_payment(d, din, dout)
            ctk.CTkButton(box, text="BOOK NOW", fg_color=COLOR_PRIMARY, command=pre_book).pack(pady=10)
        else:
            ctk.CTkButton(box, text="Login to Book", fg_color=COLOR_SECONDARY, command=self.show_login_screen).pack(pady=10)

    # ========================================================
    # 4. PAYMENT (CỌC 20%)
    # ========================================================
    def show_confirm_payment(self, room, din, dout):
        self.clear_screen()
        user = self.auth_ctrl.current_user
        
        delta = (dout - din).days
        total_price = float(room['Overnight_price']) * delta
        deposit = total_price * 0.2  # [UPDATE] 20% Deposit
        
        card = ctk.CTkFrame(self.main_container, fg_color="white", width=700, corner_radius=20); card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="SECURE PAYMENT", font=("Arial", 26, "bold"), text_color=COLOR_PRIMARY).pack(pady=20)
        
        sm = ctk.CTkFrame(card, fg_color="#eff6ff", corner_radius=15); sm.pack(fill="x", padx=50, pady=10)
        txt = f"Room: {room['Room_Num']} | {din} to {dout} ({delta} nights)\nTotal: {int(total_price):,} VND"
        ctk.CTkLabel(sm, text=txt, font=FONT_BODY, text_color=COLOR_TEXT).pack(padx=20, pady=10)
        ctk.CTkLabel(card, text=f"DEPOSIT (20%): {int(deposit):,} VND", font=("Arial", 18, "bold"), text_color="red").pack(pady=5)

        form = ctk.CTkFrame(card, fg_color="transparent"); form.pack(fill="x", padx=50)
        ctk.CTkLabel(form, text="Guest Name", text_color="gray").pack(anchor="w")
        e_name = ctk.CTkEntry(form, width=600); e_name.pack(pady=5); e_name.insert(0, user.full_name)
        ctk.CTkLabel(form, text="Phone", text_color="gray").pack(anchor="w")
        e_phone = ctk.CTkEntry(form, width=600); e_phone.pack(pady=5); e_phone.insert(0, user.phone or "")

        btns = ctk.CTkFrame(card, fg_color="transparent"); btns.pack(pady=30)
        ctk.CTkButton(btns, text="Back", fg_color="gray", width=120, command=lambda: self.show_room_detail(room['Room_Num'])).pack(side="left", padx=10)
        
        def pay():
            if not e_name.get() or not e_phone.get(): messagebox.showerror("Error", "Missing Info"); return
            ok, msg = self.book_ctrl.create_booking(user.user_id, room['Room_Num'], din, dout, total_price)
            if ok: messagebox.showinfo("Success", f"Booked!\nID: {msg}"); self.show_home_screen()
            else: messagebox.showerror("Error", msg)
        ctk.CTkButton(btns, text="Confirm & Pay", fg_color=COLOR_PRIMARY, width=200, command=pay).pack(side="left", padx=10)

    # ========================================================
    # 5. STAFF DASHBOARD
    # ========================================================
    def show_staff_dashboard(self):
        self.clear_screen()
        header = ctk.CTkFrame(self.main_container, height=60, fg_color="white", corner_radius=0); header.pack(fill="x")
        ctk.CTkLabel(header, text="RECEPTION DESK", font=("Arial", 20, "bold"), text_color=COLOR_PRIMARY).pack(side="left", padx=30)
        ctk.CTkButton(header, text="Logout", fg_color="red", width=80, command=self.logout_action).pack(side="right", padx=20)

        body = ctk.CTkFrame(self.main_container, fg_color="transparent"); body.pack(fill="both", expand=True, padx=20, pady=20)
        body.grid_columnconfigure(0, weight=4); body.grid_columnconfigure(1, weight=6); body.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(body, fg_color="white", corner_radius=15); left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        ctk.CTkLabel(left, text="Operations", font=("Arial", 16, "bold")).pack(pady=15, padx=15, anchor="w")
        sb = ctk.CTkScrollableFrame(left, fg_color="transparent"); sb.pack(fill="both", expand=True, padx=10)
        
        for b in self.book_ctrl.get_all_bookings_for_staff():
            if b['Status_Book'] in ['Completed', 'Cancelled']: continue
            c = ctk.CTkFrame(sb, fg_color="#f8fafc", border_width=1, border_color="#e2e8f0"); c.pack(fill="x", pady=5)
            ctk.CTkLabel(c, text=f"{b['Full_Name']} (Rm.{b['Room_Num']})", font=("Arial",13,"bold")).pack(anchor="w", padx=10)
            ctk.CTkLabel(c, text=f"{b['Check_in']} -> {b['Check_out']}", font=("Arial",11), text_color="gray").pack(anchor="w", padx=10)
            bf = ctk.CTkFrame(c, fg_color="transparent"); bf.pack(fill="x", padx=10, pady=5)
            if b['Status_Book']=='Confirmed': 
                ctk.CTkButton(bf, text="Check In", height=25, width=80, fg_color="green", command=lambda x=b['Booking_ID']: self.staff_act(x,'checkin')).pack(side="right")
            elif b['Status_Book']=='Checked_in': 
                ctk.CTkButton(bf, text="Check Out", height=25, width=80, fg_color=COLOR_PRIMARY, command=lambda x=b['Booking_ID']: self.staff_act(x,'checkout')).pack(side="right")

        right = ctk.CTkFrame(body, fg_color="white", corner_radius=15); right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        ctk.CTkLabel(right, text="Room Map", font=("Arial", 16, "bold")).pack(pady=15, padx=15, anchor="w")
        sm = ctk.CTkScrollableFrame(right, fg_color="transparent"); sm.pack(fill="both", expand=True, padx=10)
        sm.grid_columnconfigure((0,1,2), weight=1)
        
        for i, r in enumerate(self.book_ctrl.get_room_status_map()):
            st = r['Current_Status']
            bg = "#dcfce7" if st=='Available' else ("#fee2e2" if st=='Occupied' else "#f1f5f9")
            cd = ctk.CTkFrame(sm, fg_color=bg, corner_radius=10); cd.grid(row=i//3, column=i%3, padx=5, pady=5, sticky="nsew")
            ctk.CTkLabel(cd, text=f"P.{r['Room_Num']}", font=("Arial",14,"bold")).pack(pady=5)
            ctk.CTkLabel(cd, text=st, font=("Arial",11)).pack()
            if st=='Available': ctk.CTkButton(cd, text="Walk-in", height=20, width=60, fg_color="white", text_color="green", command=lambda d=r: self.show_walkin_modal(d)).pack(pady=5)

    def staff_act(self, bid, act):
        if act == 'checkin': self.book_ctrl.check_in_guest(bid)
        elif act == 'checkout': self.book_ctrl.check_out_guest(bid)
        if self.auth_ctrl.current_user.role == 'Admin': self.render_admin("staff_view")
        else: self.show_staff_dashboard()

    def show_walkin_modal(self, room_data):
        win = ctk.CTkToplevel(self); win.geometry("500x600"); win.transient(self); win.grab_set()
        ctk.CTkLabel(win, text="WALK-IN", font=("Arial", 18, "bold")).pack(pady=20)
        
        price = float(room_data['Overnight_Price'])
        fi = ctk.CTkFrame(win, fg_color="transparent"); fi.pack(fill="x", padx=40)
        ctk.CTkLabel(fi, text="Name").pack(anchor="w"); en = ctk.CTkEntry(fi, width=400); en.pack(pady=5)
        ctk.CTkLabel(fi, text="Phone").pack(anchor="w"); ep = ctk.CTkEntry(fi, width=400); ep.pack(pady=5)
        
        fd = ctk.CTkFrame(win, fg_color="transparent"); fd.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(fd, text="In").grid(row=0, column=0); ci = self.create_date_picker(fd, datetime.date.today()); ci.grid(row=1, column=0, padx=5)
        ctk.CTkLabel(fd, text="Out").grid(row=0, column=1); co = self.create_date_picker(fd, datetime.date.today()+datetime.timedelta(days=1)); co.grid(row=1, column=1, padx=5)
        
        lbl = ctk.CTkLabel(win, text=f"Total: {int(price):,} VND", font=("Arial",16,"bold"), text_color="red"); lbl.pack(pady=20)
        def up(e):
            try: d=(co.get_date()-ci.get_date()).days; d=1 if d<1 else d; lbl.configure(text=f"Total: {int(price*d):,} VND")
            except: pass
        ci.bind("<<DateEntrySelected>>", up); co.bind("<<DateEntrySelected>>", up)

        def conf():
            d = (co.get_date()-ci.get_date()).days; t = price * (1 if d<1 else d)
            ok, m = self.book_ctrl.process_walkin(en.get(), ep.get(), room_data['Room_Num'], ci.get_date(), co.get_date(), t)
            if ok: messagebox.showinfo("OK", m); win.destroy(); 
            if self.auth_ctrl.current_user.role=='Admin': self.render_admin("staff_view")
            else: self.show_staff_dashboard()
        ctk.CTkButton(win, text="CONFIRM", fg_color="green", command=conf).pack()

    # ========================================================
    # 6. ADMIN DASHBOARD
    # ========================================================
    def show_admin_dashboard(self):
        self.clear_screen()
        self.grid_columnconfigure(0, weight=0); self.grid_columnconfigure(1, weight=1); self.grid_rowconfigure(0, weight=1)
        side = ctk.CTkFrame(self.main_container, width=220, corner_radius=0, fg_color="#1e293b"); side.pack(side="left", fill="y")
        ctk.CTkLabel(side, text="ADMIN", font=("Arial", 24, "bold"), text_color="white").pack(pady=40)
        def b(t, c): ctk.CTkButton(side, text=t, fg_color="transparent", hover_color="#334155", anchor="w", height=45, command=c).pack(fill="x", padx=10)
        b("Overview", lambda: self.render_admin("overview")); b("Reception", lambda: self.render_admin("staff_view"))
        b("Rooms", lambda: self.render_admin("rooms")); b("Users", lambda: self.render_admin("users")); b("Bookings", lambda: self.render_admin("bookings"))
        ctk.CTkButton(side, text="Logout", fg_color="red", command=self.logout_action).pack(side="bottom", pady=20, padx=20, fill="x")
        self.adm_area = ctk.CTkFrame(self.main_container, fg_color="#f1f5f9", corner_radius=0); self.adm_area.pack(side="right", fill="both", expand=True)
        self.render_admin("overview")

    def render_admin(self, page):
        for w in self.adm_area.winfo_children(): w.destroy()
        if page == "staff_view": 
            # Reuse logic staff view nhưng trong frame admin
            ctk.CTkLabel(self.adm_area, text="Reception Desk", font=("Arial",24,"bold")).pack(anchor="w", padx=30, pady=20)
            # (Phần này lặp lại logic Staff Dashboard ở trên, rút gọn cho đỡ dài dòng)
            # Trong thực tế nên tách ra hàm riêng, nhưng để copy-paste thì mình dùng trick:
            # Gọi lại UI vẽ vào self.adm_area (bạn có thể copy phần body của show_staff_dashboard vào đây)
            # Tạm thời hiển thị nút:
            ctk.CTkButton(self.adm_area, text="Launch Staff View Fullscreen", command=self.show_staff_dashboard).pack(pady=50)
            return

        ctk.CTkLabel(self.adm_area, text=page.upper(), font=("Arial",24,"bold")).pack(anchor="w", padx=30, pady=20)
        scroll = ctk.CTkScrollableFrame(self.adm_area, fg_color="transparent"); scroll.pack(fill="both", expand=True, padx=20)

        if page == "rooms":
            for r in self.admin_ctrl.get_all_rooms_admin():
                row = ctk.CTkFrame(scroll, fg_color="white"); row.pack(fill="x", pady=2)
                ctk.CTkLabel(row, text=f"P.{r['Room_Num']}").place(relx=0.05, rely=0.5, anchor="w")
                ctk.CTkLabel(row, text=r['Type_Name']).place(relx=0.2, rely=0.5, anchor="w")
                pv = ctk.StringVar(value=str(int(r['Overnight_Price'])))
                ctk.CTkEntry(row, textvariable=pv, width=100).place(relx=0.4, rely=0.5, anchor="w")
                sv = ctk.StringVar(value=r['Status_Room'])
                ctk.CTkComboBox(row, values=["Active","Maintenance"], variable=sv, width=110).place(relx=0.6, rely=0.5, anchor="w")
                ctk.CTkButton(row, text="Update", width=80, command=lambda n=r['Room_Num'], p=pv, s=sv: self.admin_update_room(n,p,s)).place(relx=0.85, rely=0.5, anchor="w")
        
        elif page == "overview":
            st = self.admin_ctrl.get_statistics()
            gr = ctk.CTkFrame(scroll, fg_color="transparent"); gr.pack(fill="x")
            gr.grid_columnconfigure((0,1,2), weight=1)
            def cd(c, t, v, cl): 
                f=ctk.CTkFrame(gr, fg_color=cl, height=120); f.grid(row=0,column=c,padx=10,sticky="ew")
                ctk.CTkLabel(f,text=t,text_color="white").pack(anchor="w",padx=20,pady=10)
                ctk.CTkLabel(f,text=v,text_color="white",font=("Arial",24,"bold")).pack(anchor="w",padx=20)
            cd(0, "Revenue", f"{int(st['revenue']):,} VND", "#10b981")
            cd(1, "Bookings", str(st['bookings']), "#3b82f6")
            cd(2, "Users", str(st['members']), "#6366f1")

        elif page == "users":
            for u in self.admin_ctrl.get_all_users():
                row = ctk.CTkFrame(scroll, fg_color="white"); row.pack(fill="x", pady=2)
                ctk.CTkLabel(row, text=u['Full_Name']).pack(side="left", padx=10)
                ctk.CTkLabel(row, text=u['Name_Role'], text_color="red" if u['Name_Role']=='Admin' else "green").pack(side="left", padx=10)
                if u['Name_Role']!='Admin': ctk.CTkButton(row, text="Del", fg_color="red", width=50, command=lambda x=u['User_ID']: self.admin_ctrl.delete_user(x) and self.render_admin("users")).pack(side="right")

    def admin_update_room(self, n, p, s):
        try:
            val = float(p.get())
            if val <= 0: raise ValueError # [CHECK] Price > 0
            self.admin_ctrl.update_room_price(n, val)
            self.admin_ctrl.update_room_status(n, s.get())
            messagebox.showinfo("Success", "Updated!")
        except: messagebox.showerror("Error", "Invalid Price (>0)")

    # --- PROFILE ---
    def show_profile_screen(self):
        self.clear_screen(); user = self.auth_ctrl.current_user
        nav = ctk.CTkFrame(self.main_container, height=50, fg_color="white"); nav.pack(fill="x")
        ctk.CTkButton(nav, text="Back to Home", fg_color="transparent", text_color="black", command=self.show_home_screen).pack(side="left", padx=20)
        
        content = ctk.CTkFrame(self.main_container, fg_color="transparent"); content.pack(fill="both", expand=True, padx=40, pady=40)
        content.grid_columnconfigure(0, weight=3); content.grid_columnconfigure(1, weight=7)
        
        info = ctk.CTkFrame(content, fg_color="white", corner_radius=15); info.grid(row=0, column=0, sticky="nsew", padx=(0,20))
        ctk.CTkLabel(info, text="👤", font=("Arial", 60)).pack(pady=(40,10))
        ctk.CTkLabel(info, text=user.full_name, font=("Arial", 20, "bold")).pack()
        ctk.CTkLabel(info, text=f"@{user.role}", text_color="gray").pack()
        ctk.CTkLabel(info, text=f"📧 {user.email}\n📞 {user.phone}", text_color="gray", justify="left").pack(pady=20)
        
        # [MỚI] Nút Edit Profile
        ctk.CTkButton(info, text="Edit Profile", fg_color="#3b82f6", command=self.show_edit_profile_modal).pack(pady=10)
        ctk.CTkButton(info, text="Sign Out", fg_color="#fee2e2", text_color="red", hover_color="#fecaca", command=self.logout_action).pack(side="bottom", pady=30)

        hist = ctk.CTkFrame(content, fg_color="transparent"); hist.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(hist, text="Booking History", font=("Arial", 20, "bold")).pack(anchor="w", pady=(0,20))
        scroll = ctk.CTkScrollableFrame(hist); scroll.pack(fill="both", expand=True)
        
        hists = self.book_ctrl.get_user_history(user.user_id)
        if not hists: ctk.CTkLabel(scroll, text="No history.", text_color="gray").pack(pady=20)
        for h in hists:
            card = ctk.CTkFrame(scroll, fg_color="white", border_width=1, border_color="#e5e7eb"); card.pack(fill="x", pady=5, ipadx=10, ipady=10)
            ctk.CTkLabel(card, text=f"Room {h['Room_Num']}", font=("Arial", 14, "bold"), text_color=COLOR_PRIMARY).pack(side="left")
            
            st_color = "green" if h['Status_Book']=='Confirmed' else ("blue" if h['Status_Book']=='Checked_in' else "gray")
            ctk.CTkLabel(card, text=h['Status_Book'], text_color=st_color, font=("Arial",11,"bold")).pack(side="right")
            
            # [MỚI] Nút Hủy phòng
            if h['Status_Book'] == 'Confirmed':
                ctk.CTkButton(card, text="Cancel", fg_color="#fee2e2", text_color="red", width=60, height=25,
                              command=lambda bid=h['Booking_ID']: self.user_cancel_booking(bid)).pack(side="right", padx=10)

            ctk.CTkLabel(card, text=f"{h['Check_in']} -> {h['Check_out']}", text_color="gray").pack(side="left", padx=20)

    # [MỚI] Modal sửa thông tin
    def show_edit_profile_modal(self):
        win = ctk.CTkToplevel(self); win.geometry("400x400"); win.title("Edit Profile")
        win.transient(self); win.grab_set()
        
        user = self.auth_ctrl.current_user
        ctk.CTkLabel(win, text="EDIT PROFILE", font=("Arial",18,"bold")).pack(pady=20)
        
        e_n = ctk.CTkEntry(win, placeholder_text="Name"); e_n.pack(pady=5); e_n.insert(0, user.full_name)
        e_p = ctk.CTkEntry(win, placeholder_text="Phone"); e_p.pack(pady=5); e_p.insert(0, user.phone)
        e_pw = ctk.CTkEntry(win, placeholder_text="New Password (Optional)", show="*"); e_pw.pack(pady=5)
        
        def save():
            ok, msg = self.auth_ctrl.update_profile(user.user_id, e_n.get(), e_p.get(), e_pw.get())
            messagebox.showinfo("Result", msg)
            if ok: win.destroy(); self.show_profile_screen() # Refresh
        
        ctk.CTkButton(win, text="Save Changes", command=save).pack(pady=20)

    # [MỚI] User Hủy phòng
    def user_cancel_booking(self, bid):
        if messagebox.askyesno("Cancel Booking", "Are you sure? You will lose the 20% deposit."):
            ok, msg = self.book_ctrl.cancel_booking_user(bid)
            messagebox.showinfo("Result", msg)
            if ok: self.show_profile_screen() # Refresh history

    # --- REGISTER ---
    def show_register_screen(self):
        self.clear_screen()
        
        # Nút Back
        ctk.CTkButton(self.main_container, text="Back", width=80, fg_color="transparent", text_color="black", 
                      command=self.show_login_screen).place(x=20, y=20)
        
        # Khung Đăng ký
        c = ctk.CTkFrame(self.main_container, fg_color="white", width=400)
        c.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(c, text="REGISTER", font=FONT_H1, text_color=COLOR_PRIMARY).pack(pady=20)
        
        # Các ô nhập liệu
        e_n = ctk.CTkEntry(c, placeholder_text="Full Name", width=300, height=40)
        e_n.pack(pady=5)
        
        e_m = ctk.CTkEntry(c, placeholder_text="Email (e.g., user@gmail.com)", width=300, height=40)
        e_m.pack(pady=5)
        
        e_p = ctk.CTkEntry(c, placeholder_text="Password", show="*", width=300, height=40)
        e_p.pack(pady=5)
        
        e_ph = ctk.CTkEntry(c, placeholder_text="Phone (10 digits)", width=300, height=40)
        e_ph.pack(pady=5)
        
        # --- [FIX LOGIC] HÀM XỬ LÝ ĐĂNG KÝ ---
        def handle_register():
            # Gọi controller để xử lý và nhận về kết quả (success) và thông báo (msg)
            success, msg = self.auth_ctrl.register(e_n.get(), e_m.get(), e_p.get(), e_ph.get())
            
            if success:
                # Nếu thành công: Hiện thông báo Xanh -> Chuyển về Login
                messagebox.showinfo("Success", msg)
                self.show_login_screen()
            else:
                # Nếu thất bại: Hiện thông báo Đỏ -> Giữ nguyên màn hình để sửa
                messagebox.showerror("Registration Failed", msg)
        
        # Gán hàm xử lý vào nút Submit
        ctk.CTkButton(c, text="Create Account", width=300, height=45, fg_color=COLOR_PRIMARY, 
                      command=handle_register).pack(pady=20)
        
        ctk.CTkButton(c, text="Back to Login", fg_color="transparent", text_color="gray", 
                      command=self.show_login_screen).pack(pady=5)

    # --- FORGOT PASS (Thêm nút Back) ---
    def show_forgot_password(self):
        self.clear_screen(); c = ctk.CTkFrame(self.main_container, fg_color="white"); c.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(c, text="RESET PASS", font=FONT_H1).pack(pady=20)
        e_e = ctk.CTkEntry(c, placeholder_text="Email"); e_e.pack(pady=10)
        
        def send():
            if self.auth_ctrl.check_email_exist(e_e.get()):
                self.otp = str(random.randint(1000,9999)); self.tmp_email = e_e.get()
                messagebox.showinfo("OTP", f"Code: {self.otp}")
                for w in c.winfo_children(): w.destroy()
                verify()
            else: messagebox.showerror("Error", "Email not found")

        def verify():
            ctk.CTkLabel(c, text="VERIFY", font=FONT_H1).pack(pady=20)
            e_o = ctk.CTkEntry(c, placeholder_text="OTP"); e_o.pack(pady=5)
            e_n = ctk.CTkEntry(c, placeholder_text="New Pass"); e_n.pack(pady=5)
            def change():
                if e_o.get() == self.otp:
                    self.auth_ctrl.update_password(self.tmp_email, e_n.get())
                    messagebox.showinfo("Success", "Pass changed"); self.show_login_screen()
                else: messagebox.showerror("Error", "Wrong OTP")
            ctk.CTkButton(c, text="Change", command=change).pack(pady=20)
            
            # [MỚI] Nút Back quay lại nhập Email
            ctk.CTkButton(c, text="Back", fg_color="transparent", text_color="gray", command=self.show_forgot_password).pack(pady=5)

        ctk.CTkButton(c, text="Send OTP", command=send).pack(pady=20)
        ctk.CTkButton(c, text="Back", fg_color="transparent", text_color="black", command=self.show_login_screen).pack()