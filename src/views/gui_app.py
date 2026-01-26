import customtkinter as ctk
from tkinter import messagebox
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
    # 1. LOGIN SCREEN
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
            else:
                messagebox.showerror("Login Failed", msg)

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
        
        banner_container = ctk.CTkFrame(content, fg_color="transparent")
        banner_container.pack(fill="x", padx=40, pady=20)
        
        banner_img = load_local_image("banner.jpg", size=(1200, 300))
        if banner_img:
            ctk.CTkLabel(banner_container, text="", image=banner_img, corner_radius=10).pack()
            
            search_frame = ctk.CTkFrame(banner_container, fg_color=COLOR_WHITE, corner_radius=15, height=80)
            search_frame.place(relx=0.5, rely=0.85, anchor="center", relwidth=0.85)
            
            chk_date = ctk.CTkCheckBox(search_frame, text="Filter Date", variable=self.use_date_filter, command=self.toggle_date_inputs, width=60)
            chk_date.place(relx=0.02, rely=0.35)

            ctk.CTkLabel(search_frame, text="Check-in:", font=("Arial", 11), text_color="gray").place(relx=0.15, rely=0.2)
            self.home_cal_in = self.create_date_picker(search_frame, self.search_check_in_date)
            self.home_cal_in.place(relx=0.15, rely=0.5)

            ctk.CTkLabel(search_frame, text="Check-out:", font=("Arial", 11), text_color="gray").place(relx=0.35, rely=0.2)
            self.home_cal_out = self.create_date_picker(search_frame, self.search_check_out_date)
            self.home_cal_out.place(relx=0.35, rely=0.5)
            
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
        
        grid_frame = ctk.CTkFrame(content, fg_color="transparent")
        grid_frame.pack(fill="both", padx=40, pady=10)
        
        if not rooms:
            ctk.CTkLabel(grid_frame, text="No rooms found matching your criteria.", font=("Arial", 16)).pack(pady=50)

        for i, room in enumerate(rooms):
            col = i % 3; row = i // 3
            card = ctk.CTkFrame(grid_frame, fg_color=COLOR_WHITE, corner_radius=15)
            card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            
            try: r_num = int(room['Room_Num']); img_idx = (r_num % 6) or 6
            except: img_idx = 1
            
            img_obj = load_local_image(f"room-{img_idx}.jpg", size=(340, 200))
            if img_obj: ctk.CTkLabel(card, text="", image=img_obj, corner_radius=15).pack(pady=10, padx=10)
            
            ctk.CTkLabel(card, text=room.get('Type_Name', '').upper(), font=("Arial", 10, "bold"), text_color="gray").pack(anchor="w", padx=20)
            ctk.CTkLabel(card, text=f"PHÒNG {room['Room_Num']}", font=FONT_H2, text_color=COLOR_TEXT).pack(anchor="w", padx=20)
            ctk.CTkLabel(card, text=f"{int(room['Overnight_price']):,} VND", font=FONT_H2, text_color=COLOR_PRIMARY).pack(anchor="w", padx=20, pady=5)
            
            ctk.CTkButton(card, text="VIEW DETAIL & BOOK", fg_color=COLOR_PRIMARY, font=FONT_BTN, height=40,
                          command=lambda r=room['Room_Num']: self.show_room_detail(r)).pack(fill="x", padx=20, pady=20)

        grid_frame.grid_columnconfigure((0,1,2), weight=1)

    def toggle_date_inputs(self):
        state = "normal" if self.use_date_filter.get() else "disabled"
        self.home_cal_in.configure(state=state)
        self.home_cal_out.configure(state=state)

    def perform_search(self):
        if self.use_date_filter.get():
            self.search_check_in_date = self.home_cal_in.get_date()
            self.search_check_out_date = self.home_cal_out.get_date()
            if self.search_check_out_date <= self.search_check_in_date:
                messagebox.showerror("Error", "Check-out date must be after Check-in date.")
                return
        self.show_home_screen()

    def logout_action(self): 
        self.auth_ctrl.logout()
        self.show_login_screen()

    # ========================================================
    # 3. ROOM DETAIL
    # ========================================================
    def show_room_detail(self, room_num):
        self.clear_screen()
        detail = self.book_ctrl.get_room_detail(room_num)
        
        nav = ctk.CTkFrame(self.main_container, height=50, fg_color="transparent"); nav.pack(fill="x", padx=40, pady=10)
        ctk.CTkButton(nav, text="← Back to list", fg_color="transparent", text_color=COLOR_TEXT, width=80, anchor="w", command=self.show_home_screen).pack(side="left")

        content = ctk.CTkFrame(self.main_container, fg_color=COLOR_WHITE, corner_radius=20)
        content.pack(fill="both", expand=True, padx=40, pady=(0, 40))
        content.grid_columnconfigure(0, weight=6); content.grid_columnconfigure(1, weight=4) 

        try: r_num = int(room_num); img_idx = (r_num % 6) or 6
        except: img_idx = 1
        img_obj = load_local_image(f"room-{img_idx}.jpg", size=(700, 500))
        if img_obj: ctk.CTkLabel(content, text="", image=img_obj, corner_radius=20).grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        info = ctk.CTkFrame(content, fg_color="transparent"); info.grid(row=0, column=1, sticky="ns", padx=30, pady=40)
        ctk.CTkLabel(info, text=detail.get('Type_Name', '').upper(), font=("Arial", 12, "bold"), text_color=COLOR_SECONDARY).pack(anchor="w")
        ctk.CTkLabel(info, text=f"Phòng {detail['Room_Num']}", font=("Arial", 36, "bold"), text_color=COLOR_TEXT).pack(anchor="w", pady=(5,10))
        
        ctk.CTkLabel(info, text=f"{detail.get('Description','')}\nAmenities: {detail.get('Amenities','')}", font=FONT_BODY, text_color="gray", justify="left", wraplength=350).pack(anchor="w", pady=20)
        ctk.CTkLabel(info, text=f"{int(detail['Overnight_price']):,} VND / Night", font=("Arial", 32, "bold"), text_color=COLOR_PRIMARY).pack(anchor="w")

        box = ctk.CTkFrame(info, fg_color="#f0f9ff", border_width=1, border_color="#bae6fd", corner_radius=15)
        box.pack(fill="x", pady=30, ipady=15, ipadx=15)
        
        if self.auth_ctrl.current_user:
            ctk.CTkLabel(box, text="Confirm Dates", font=("Arial", 16, "bold"), text_color=COLOR_PRIMARY).pack(pady=(0,15))
            
            d_frame = ctk.CTkFrame(box, fg_color="transparent"); d_frame.pack()
            
            ctk.CTkLabel(d_frame, text="Check-in:", text_color="gray").grid(row=0, column=0, padx=5, sticky="w")
            self.detail_cal_in = self.create_date_picker(d_frame, self.search_check_in_date)
            self.detail_cal_in.grid(row=1, column=0, padx=5, pady=(0,10))
            
            ctk.CTkLabel(d_frame, text="Check-out:", text_color="gray").grid(row=0, column=1, padx=5, sticky="w")
            self.detail_cal_out = self.create_date_picker(d_frame, self.search_check_out_date)
            self.detail_cal_out.grid(row=1, column=1, padx=5, pady=(0,10))

            ctk.CTkButton(box, text="BOOK NOW", fg_color=COLOR_PRIMARY, font=("Arial", 14, "bold"), height=45, width=250,
                          command=lambda: self.pre_process_booking(detail)).pack(pady=10)
        else:
            ctk.CTkButton(box, text="Login to Book", fg_color=COLOR_SECONDARY, height=45, width=250, command=self.show_login_screen).pack(pady=10)

    def pre_process_booking(self, room_detail):
        d_in = self.detail_cal_in.get_date()
        d_out = self.detail_cal_out.get_date()
        
        if d_in < datetime.date.today(): messagebox.showerror("Error", "Check-in date invalid."); return
        if d_out <= d_in: messagebox.showerror("Error", "Check-out must be after Check-in."); return
            
        self.show_confirm_payment(room_detail, d_in, d_out)

    # ========================================================
    # 4. PAYMENT
    # ========================================================
    def show_confirm_payment(self, room_detail, d_in, d_out):
        self.clear_screen()
        user = self.auth_ctrl.current_user
        
        delta = (d_out - d_in).days
        total_price = float(room_detail['Overnight_price']) * delta
        deposit = total_price * 0.5
        
        card = ctk.CTkFrame(self.main_container, fg_color="white", width=700, corner_radius=20)
        card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="SECURE PAYMENT", font=("Arial", 26, "bold"), text_color=COLOR_PRIMARY).pack(pady=20)
        
        summary = ctk.CTkFrame(card, fg_color="#eff6ff", corner_radius=15)
        summary.pack(fill="x", padx=50, pady=10)
        txt = f"Room: {room_detail['Room_Num']} | {d_in} to {d_out} ({delta} nights)\nTotal: {int(total_price):,} VND"
        ctk.CTkLabel(summary, text=txt, font=FONT_BODY, text_color=COLOR_TEXT).pack(padx=20, pady=10)
        ctk.CTkLabel(card, text=f"DEPOSIT (50%): {int(deposit):,} VND", font=("Arial", 18, "bold"), text_color="red").pack(pady=5)

        form = ctk.CTkFrame(card, fg_color="transparent"); form.pack(fill="x", padx=50)
        ctk.CTkLabel(form, text="Guest Name", text_color="gray").pack(anchor="w")
        e_name = ctk.CTkEntry(form, width=600, height=40); e_name.pack(pady=5); e_name.insert(0, user.full_name)
        ctk.CTkLabel(form, text="Phone", text_color="gray").pack(anchor="w")
        e_phone = ctk.CTkEntry(form, width=600, height=40); e_phone.pack(pady=5); e_phone.insert(0, user.phone or "")

        btns = ctk.CTkFrame(card, fg_color="transparent"); btns.pack(pady=30)
        ctk.CTkButton(btns, text="Back", fg_color="gray", width=120, command=lambda: self.show_room_detail(room_detail['Room_Num'])).pack(side="left", padx=10)
        ctk.CTkButton(btns, text="Confirm & Pay", fg_color=COLOR_PRIMARY, width=200, 
                      command=lambda: self.finalize_booking_with_info(user, room_detail, d_in, d_out, total_price, e_name.get(), e_phone.get())).pack(side="left", padx=10)

    def finalize_booking_with_info(self, user, room, d_in, d_out, total, r_name, r_phone):
        if not r_name or not r_phone: messagebox.showerror("Error", "Missing info"); return
        success, msg = self.book_ctrl.create_booking(user.user_id, room['Room_Num'], d_in, d_out, total)
        if success: 
            messagebox.showinfo("Success", f"Booked!\nID: {msg}")
            self.show_home_screen()
        else: messagebox.showerror("Error", msg)

    # ========================================================
    # 5. STAFF DASHBOARD (Dành cho tài khoản Staff)
    # ========================================================
    def show_staff_dashboard(self):
        self.clear_screen()
        # Header
        header = ctk.CTkFrame(self.main_container, height=60, fg_color="white", corner_radius=0); header.pack(fill="x")
        ctk.CTkLabel(header, text="RECEPTION DESK", font=("Arial", 20, "bold"), text_color=COLOR_PRIMARY).pack(side="left", padx=30)
        ctk.CTkButton(header, text="Logout", fg_color="#fee2e2", text_color="red", hover_color="#fecaca", width=80, command=self.logout_action).pack(side="right", padx=20)

        # Body 2 cột
        body = ctk.CTkFrame(self.main_container, fg_color="transparent"); body.pack(fill="both", expand=True, padx=20, pady=20)
        body.grid_columnconfigure(0, weight=4); body.grid_columnconfigure(1, weight=6); body.grid_rowconfigure(0, weight=1)

        # Cột Trái: List Booking
        left_panel = ctk.CTkFrame(body, fg_color="white", corner_radius=15); left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        ctk.CTkLabel(left_panel, text="Today's Check-in / Out", font=("Arial", 16, "bold")).pack(pady=15, padx=15, anchor="w")
        scroll_book = ctk.CTkScrollableFrame(left_panel, fg_color="transparent"); scroll_book.pack(fill="both", expand=True, padx=10, pady=10)
        
        for b in self.book_ctrl.get_all_bookings_for_staff():
            if b['Status_Book'] == 'Completed': continue
            card = ctk.CTkFrame(scroll_book, fg_color="#f8fafc", border_width=1, border_color="#e2e8f0"); card.pack(fill="x", pady=5)
            ctk.CTkLabel(card, text=f"{b['Full_Name']} (Rm.{b['Room_Num']})", font=("Arial",13,"bold")).pack(anchor="w", padx=10)
            ctk.CTkLabel(card, text=f"{b['Check_in']} -> {b['Check_out']}", font=("Arial",11), text_color="gray").pack(anchor="w", padx=10)
            
            btn_frame = ctk.CTkFrame(card, fg_color="transparent"); btn_frame.pack(fill="x", padx=10, pady=5)
            if b['Status_Book'] == 'Confirmed':
                ctk.CTkLabel(btn_frame, text="CONFIRMED", text_color="green", font=("Arial",11,"bold")).pack(side="left")
                ctk.CTkButton(btn_frame, text="Check In", height=25, width=80, fg_color=COLOR_GREEN, command=lambda bid=b['Booking_ID']: self.staff_act(bid, 'checkin')).pack(side="right")
            elif b['Status_Book'] == 'Checked_in':
                ctk.CTkLabel(btn_frame, text="IN-HOUSE", text_color="blue", font=("Arial",11,"bold")).pack(side="left")
                ctk.CTkButton(btn_frame, text="Check Out", height=25, width=80, fg_color=COLOR_PRIMARY, command=lambda bid=b['Booking_ID']: self.staff_act(bid, 'checkout')).pack(side="right")

        # Cột Phải: Map & Walk-in
        right_panel = ctk.CTkFrame(body, fg_color="white", corner_radius=15); right_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        top_r = ctk.CTkFrame(right_panel, fg_color="transparent"); top_r.pack(fill="x", padx=20, pady=15)
        ctk.CTkLabel(top_r, text="Live Room Status", font=("Arial", 16, "bold")).pack(side="left")
        ctk.CTkLabel(top_r, text="🟩 Avail  🟥 Occupied  ⬜ Maint", font=("Arial", 11), text_color="gray").pack(side="right")

        scroll_map = ctk.CTkScrollableFrame(right_panel, fg_color="transparent"); scroll_map.pack(fill="both", expand=True, padx=10)
        scroll_map.grid_columnconfigure((0,1,2), weight=1)
        
        for i, r in enumerate(self.book_ctrl.get_room_status_map()):
            st = r['Current_Status']
            bg_c = "#dcfce7" if st=='Available' else ("#fee2e2" if st=='Occupied' else "#f1f5f9")
            bd_c = "green" if st=='Available' else ("red" if st=='Occupied' else "gray")
            card = ctk.CTkFrame(scroll_map, fg_color=bg_c, border_width=2, border_color=bd_c, corner_radius=10)
            card.grid(row=i//3, column=i%3, padx=8, pady=8, sticky="nsew")
            ctk.CTkLabel(card, text=f"P.{r['Room_Num']}", font=("Arial", 16, "bold")).pack(pady=(10,5))
            ctk.CTkLabel(card, text=st, font=("Arial", 11, "bold"), text_color=bd_c).pack(pady=5)
            if st == 'Available':
                ctk.CTkButton(card, text="Walk-in", height=25, width=70, fg_color="white", text_color="green", hover_color="#f0fdf4",
                              command=lambda d=r: self.show_walkin_modal(d)).pack(pady=(0,10))

    def staff_act(self, bid, act):
        if act == 'checkin': self.book_ctrl.check_in_guest(bid)
        elif act == 'checkout': self.book_ctrl.check_out_guest(bid)
        
        # Kiểm tra role hiện tại để reload đúng màn hình
        current_role = self.auth_ctrl.current_user.role
        if current_role == 'Admin':
            self.render_admin("staff_view") # Reload lại view Staff trong Admin
        else:
            self.show_staff_dashboard()     # Reload lại dashboard Staff thường

    # --- WALK-IN MODAL ---
    def show_walkin_modal(self, room_data):
        win = ctk.CTkToplevel(self); win.title(f"Walk-in: Room {room_data['Room_Num']}"); win.geometry("500x600")
        win.transient(self); win.grab_set()
        
        ctk.CTkLabel(win, text=f"WALK-IN REGISTRATION", font=("Arial", 18, "bold"), text_color=COLOR_PRIMARY).pack(pady=20)
        ctk.CTkLabel(win, text=f"Room {room_data['Room_Num']} - {room_data['Type_Name']}", font=("Arial", 14)).pack()
        
        price_per_night = float(room_data['Overnight_Price'])
        
        frame_info = ctk.CTkFrame(win, fg_color="transparent"); frame_info.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(frame_info, text="Guest Name").pack(anchor="w")
        e_name = ctk.CTkEntry(frame_info, width=400); e_name.pack(pady=5)
        ctk.CTkLabel(frame_info, text="Phone Number").pack(anchor="w")
        e_phone = ctk.CTkEntry(frame_info, width=400); e_phone.pack(pady=5)
        
        frame_date = ctk.CTkFrame(win, fg_color="transparent"); frame_date.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(frame_date, text="Check-in").grid(row=0, column=0, padx=5, sticky="w")
        cal_in = self.create_date_picker(frame_date, datetime.date.today()); cal_in.grid(row=1, column=0, padx=5)
        
        ctk.CTkLabel(frame_date, text="Check-out").grid(row=0, column=1, padx=5, sticky="w")
        cal_out = self.create_date_picker(frame_date, datetime.date.today() + datetime.timedelta(days=1)); cal_out.grid(row=1, column=1, padx=5)
        
        lbl_total = ctk.CTkLabel(win, text=f"Total: {int(price_per_night):,} VND", font=("Arial", 16, "bold"), text_color="red")
        lbl_total.pack(pady=20)
        
        def update_price(e):
            try:
                d1, d2 = cal_in.get_date(), cal_out.get_date()
                days = (d2 - d1).days
                if days < 1: days = 1
                total = price_per_night * days
                lbl_total.configure(text=f"Total: {int(total):,} VND ({days} nights)")
            except: pass
            
        cal_in.bind("<<DateEntrySelected>>", update_price)
        cal_out.bind("<<DateEntrySelected>>", update_price)

        def confirm():
            d1, d2 = cal_in.get_date(), cal_out.get_date()
            if d1 < datetime.date.today(): messagebox.showerror("Error", "Invalid Check-in"); return
            if d2 <= d1: messagebox.showerror("Error", "Invalid Check-out"); return
            if not e_name.get() or not e_phone.get(): messagebox.showerror("Error", "Missing Info"); return
            
            days = (d2 - d1).days
            total = price_per_night * days
            
            ok, msg = self.book_ctrl.process_walkin(e_name.get(), e_phone.get(), room_data['Room_Num'], d1, d2, total)
            if ok: 
                messagebox.showinfo("Success", msg)
                win.destroy()
                # Reload lại view tùy theo role
                if self.auth_ctrl.current_user.role == 'Admin': self.render_admin("staff_view")
                else: self.show_staff_dashboard()
            else: messagebox.showerror("Error", msg)

        ctk.CTkButton(win, text="CONFIRM & CHECK-IN", fg_color=COLOR_GREEN, height=40, command=confirm).pack(pady=10)

    # ========================================================
    # 6. ADMIN DASHBOARD (SIDEBAR + STAFF VIEW INTEGRATION)
    # ========================================================
    def show_admin_dashboard(self):
        self.clear_screen()
        self.grid_columnconfigure(0, weight=0); self.grid_columnconfigure(1, weight=1); self.grid_rowconfigure(0, weight=1)
        
        side = ctk.CTkFrame(self.main_container, width=220, corner_radius=0, fg_color="#1e293b"); side.pack(side="left", fill="y")
        ctk.CTkLabel(side, text="ADMIN", font=("Arial", 24, "bold"), text_color="white").pack(pady=40)
        
        def btn(txt, cmd): ctk.CTkButton(side, text=txt, fg_color="transparent", hover_color="#334155", anchor="w", height=45, command=cmd).pack(fill="x", padx=10)
        btn("📊 Overview", lambda: self.render_admin("overview"))
        btn("🛎️ Reception Desk", lambda: self.render_admin("staff_view")) # Nút mới
        btn("🏨 Room Manager", lambda: self.render_admin("rooms"))
        btn("👥 Users", lambda: self.render_admin("users"))
        btn("📅 Bookings", lambda: self.render_admin("bookings"))
        ctk.CTkButton(side, text="Logout", fg_color="#ef4444", command=self.logout_action).pack(side="bottom", pady=20, padx=20, fill="x")

        self.adm_area = ctk.CTkFrame(self.main_container, fg_color="#f1f5f9", corner_radius=0); self.adm_area.pack(side="right", fill="both", expand=True)
        self.render_admin("overview")

    def render_admin(self, page):
        for w in self.adm_area.winfo_children(): w.destroy()
        
        # [MỚI] Tích hợp giao diện Staff vào Admin
        if page == "staff_view":
            ctk.CTkLabel(self.adm_area, text="Reception Desk Operations", font=("Arial", 24, "bold"), text_color="#334155").pack(anchor="w", padx=30, pady=20)
            # Copy logic tạo layout 2 cột từ show_staff_dashboard, nhưng parent là self.adm_area
            body = ctk.CTkFrame(self.adm_area, fg_color="transparent"); body.pack(fill="both", expand=True, padx=20, pady=10)
            body.grid_columnconfigure(0, weight=4); body.grid_columnconfigure(1, weight=6); body.grid_rowconfigure(0, weight=1)

            # Cột Trái: List Booking
            left_panel = ctk.CTkFrame(body, fg_color="white", corner_radius=15); left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
            ctk.CTkLabel(left_panel, text="Today's Check-in / Out", font=("Arial", 16, "bold")).pack(pady=15, padx=15, anchor="w")
            scroll_book = ctk.CTkScrollableFrame(left_panel, fg_color="transparent"); scroll_book.pack(fill="both", expand=True, padx=10, pady=10)
            
            for b in self.book_ctrl.get_all_bookings_for_staff():
                if b['Status_Book'] == 'Completed': continue
                card = ctk.CTkFrame(scroll_book, fg_color="#f8fafc", border_width=1, border_color="#e2e8f0"); card.pack(fill="x", pady=5)
                ctk.CTkLabel(card, text=f"{b['Full_Name']} (Rm.{b['Room_Num']})", font=("Arial",13,"bold")).pack(anchor="w", padx=10)
                ctk.CTkLabel(card, text=f"{b['Check_in']} -> {b['Check_out']}", font=("Arial",11), text_color="gray").pack(anchor="w", padx=10)
                
                btn_frame = ctk.CTkFrame(card, fg_color="transparent"); btn_frame.pack(fill="x", padx=10, pady=5)
                if b['Status_Book'] == 'Confirmed':
                    ctk.CTkLabel(btn_frame, text="CONFIRMED", text_color="green", font=("Arial",11,"bold")).pack(side="left")
                    ctk.CTkButton(btn_frame, text="Check In", height=25, width=80, fg_color=COLOR_GREEN, command=lambda bid=b['Booking_ID']: self.staff_act(bid, 'checkin')).pack(side="right")
                elif b['Status_Book'] == 'Checked_in':
                    ctk.CTkLabel(btn_frame, text="IN-HOUSE", text_color="blue", font=("Arial",11,"bold")).pack(side="left")
                    ctk.CTkButton(btn_frame, text="Check Out", height=25, width=80, fg_color=COLOR_PRIMARY, command=lambda bid=b['Booking_ID']: self.staff_act(bid, 'checkout')).pack(side="right")

            # Cột Phải: Map & Walk-in
            right_panel = ctk.CTkFrame(body, fg_color="white", corner_radius=15); right_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
            top_r = ctk.CTkFrame(right_panel, fg_color="transparent"); top_r.pack(fill="x", padx=20, pady=15)
            ctk.CTkLabel(top_r, text="Live Room Status", font=("Arial", 16, "bold")).pack(side="left")
            ctk.CTkLabel(top_r, text="🟩 Avail  🟥 Occupied  ⬜ Maint", font=("Arial", 11), text_color="gray").pack(side="right")

            scroll_map = ctk.CTkScrollableFrame(right_panel, fg_color="transparent"); scroll_map.pack(fill="both", expand=True, padx=10)
            scroll_map.grid_columnconfigure((0,1,2), weight=1)
            
            for i, r in enumerate(self.book_ctrl.get_room_status_map()):
                st = r['Current_Status']
                bg_c = "#dcfce7" if st=='Available' else ("#fee2e2" if st=='Occupied' else "#f1f5f9")
                bd_c = "green" if st=='Available' else ("red" if st=='Occupied' else "gray")
                card = ctk.CTkFrame(scroll_map, fg_color=bg_c, border_width=2, border_color=bd_c, corner_radius=10)
                card.grid(row=i//3, column=i%3, padx=8, pady=8, sticky="nsew")
                ctk.CTkLabel(card, text=f"P.{r['Room_Num']}", font=("Arial", 16, "bold")).pack(pady=(10,5))
                ctk.CTkLabel(card, text=st, font=("Arial", 11, "bold"), text_color=bd_c).pack(pady=5)
                if st == 'Available':
                    ctk.CTkButton(card, text="Walk-in", height=25, width=70, fg_color="white", text_color="green", hover_color="#f0fdf4",
                                  command=lambda d=r: self.show_walkin_modal(d)).pack(pady=(0,10))
            return # Kết thúc xử lý cho staff_view

        # Các trang Admin khác
        title = "Room Management" if page=="rooms" else page.upper()
        ctk.CTkLabel(self.adm_area, text=title, font=("Arial", 24, "bold"), text_color="#334155").pack(anchor="w", padx=30, pady=20)
        scroll = ctk.CTkScrollableFrame(self.adm_area, fg_color="transparent"); scroll.pack(fill="both", expand=True, padx=20)

        if page == "rooms":
            head = ctk.CTkFrame(scroll, fg_color="#cbd5e1", height=40); head.pack(fill="x")
            ctk.CTkLabel(head, text="Room", font=("Arial",12,"bold")).place(relx=0.05, rely=0.5, anchor="w")
            ctk.CTkLabel(head, text="Type", font=("Arial",12,"bold")).place(relx=0.2, rely=0.5, anchor="w")
            ctk.CTkLabel(head, text="Price (VND)", font=("Arial",12,"bold")).place(relx=0.4, rely=0.5, anchor="w")
            ctk.CTkLabel(head, text="Status", font=("Arial",12,"bold")).place(relx=0.6, rely=0.5, anchor="w")
            ctk.CTkLabel(head, text="Action", font=("Arial",12,"bold")).place(relx=0.85, rely=0.5, anchor="w")

            for r in self.admin_ctrl.get_all_rooms_admin():
                row = ctk.CTkFrame(scroll, fg_color="white", height=50); row.pack(fill="x", pady=2)
                ctk.CTkLabel(row, text=f"P.{r['Room_Num']}", font=("Arial",14,"bold")).place(relx=0.05, rely=0.5, anchor="w")
                ctk.CTkLabel(row, text=r['Type_Name']).place(relx=0.2, rely=0.5, anchor="w")
                pv = ctk.StringVar(value=str(int(r['Overnight_Price'])))
                ctk.CTkEntry(row, textvariable=pv, width=100).place(relx=0.4, rely=0.5, anchor="w")
                sv = ctk.StringVar(value=r['Status_Room'])
                ctk.CTkComboBox(row, values=["Active","Maintenance"], variable=sv, width=110).place(relx=0.6, rely=0.5, anchor="w")
                ctk.CTkButton(row, text="Update", width=80, fg_color=COLOR_PRIMARY, command=lambda n=r['Room_Num'], p=pv, s=sv: self.admin_update_room(n,p,s)).place(relx=0.85, rely=0.5, anchor="w")

        elif page == "overview":
            stats = self.admin_ctrl.get_statistics()
            grid = ctk.CTkFrame(scroll, fg_color="transparent"); grid.pack(fill="x")
            grid.grid_columnconfigure((0,1,2), weight=1)
            def card(c, t, v, clr):
                f = ctk.CTkFrame(grid, fg_color=clr, height=120); f.grid(row=0, column=c, padx=10, sticky="ew")
                ctk.CTkLabel(f, text=t, text_color="white").pack(anchor="w", padx=20, pady=(20,5))
                ctk.CTkLabel(f, text=v, text_color="white", font=("Arial",24,"bold")).pack(anchor="w", padx=20)
            card(0, "Revenue", f"{int(stats['revenue']):,} VND", "#10b981")
            card(1, "Bookings", str(stats['bookings']), "#3b82f6")
            card(2, "Users", str(stats['members']), "#6366f1")

        elif page == "users":
            for u in self.admin_ctrl.get_all_users():
                row = ctk.CTkFrame(scroll, fg_color="white"); row.pack(fill="x", pady=2)
                ctk.CTkLabel(row, text=u['Full_Name']).pack(side="left", padx=10)
                ctk.CTkLabel(row, text=u['Name_Role'], text_color="red" if u['Name_Role']=='Admin' else "green").pack(side="left", padx=10)
                if u['Name_Role']!='Admin': ctk.CTkButton(row, text="Del", fg_color="red", width=50, command=lambda x=u['User_ID']: self.admin_ctrl.delete_user(x) and self.render_admin("users")).pack(side="right")

        elif page == "bookings":
            for b in self.admin_ctrl.get_all_bookings_admin():
                row = ctk.CTkFrame(scroll, fg_color="white"); row.pack(fill="x", pady=2)
                ctk.CTkLabel(row, text=f"{b['Booking_ID']} | {b['Full_Name']} | P.{b['Room_Num']} | {b['Status_Book']}").pack(side="left", padx=10)

    def admin_update_room(self, n, p, s):
        try:
            self.admin_ctrl.update_room_price(n, float(p.get()))
            self.admin_ctrl.update_room_status(n, s.get())
            messagebox.showinfo("Success", "Updated!")
        except: messagebox.showerror("Error", "Invalid Input")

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
        ctk.CTkButton(info, text="Sign Out", fg_color="#fee2e2", text_color="red", hover_color="#fecaca", command=self.logout_action).pack(side="bottom", pady=30)

        hist = ctk.CTkFrame(content, fg_color="transparent"); hist.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(hist, text="Booking History", font=("Arial", 20, "bold")).pack(anchor="w", pady=(0,20))
        scroll = ctk.CTkScrollableFrame(hist); scroll.pack(fill="both", expand=True)
        
        hists = self.book_ctrl.get_user_history(user.user_id)
        if not hists: ctk.CTkLabel(scroll, text="No history.", text_color="gray").pack(pady=20)
        for h in hists:
            card = ctk.CTkFrame(scroll, fg_color="white", border_width=1, border_color="#e5e7eb"); card.pack(fill="x", pady=5, ipadx=10, ipady=10)
            ctk.CTkLabel(card, text=f"Room {h['Room_Num']}", font=("Arial", 14, "bold"), text_color=COLOR_PRIMARY).pack(side="left")
            ctk.CTkLabel(card, text=h['Status_Book'], text_color="green" if h['Status_Book']=='Confirmed' else "blue", font=("Arial",11,"bold")).pack(side="right")
            ctk.CTkLabel(card, text=f"{h['Check_in']} -> {h['Check_out']}", text_color="gray").pack(side="left", padx=20)

    # --- REGISTER & FORGOT PASS ---
    def show_register_screen(self):
        self.clear_screen(); ctk.CTkButton(self.main_container, text="Back", command=self.show_login_screen).place(x=20,y=20)
        c = ctk.CTkFrame(self.main_container, fg_color="white"); c.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(c, text="REGISTER", font=FONT_H1).pack(pady=20)
        e_n = ctk.CTkEntry(c, placeholder_text="Name"); e_n.pack(pady=5)
        e_m = ctk.CTkEntry(c, placeholder_text="Email"); e_m.pack(pady=5)
        e_p = ctk.CTkEntry(c, placeholder_text="Pass"); e_p.pack(pady=5)
        e_ph = ctk.CTkEntry(c, placeholder_text="Phone"); e_ph.pack(pady=5)
        ctk.CTkButton(c, text="Submit", command=lambda: self.auth_ctrl.register(e_n.get(),e_m.get(),e_p.get(),e_ph.get()) and self.show_login_screen()).pack(pady=20)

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
        ctk.CTkButton(c, text="Send OTP", command=send).pack(pady=20)
        ctk.CTkButton(c, text="Back", fg_color="transparent", text_color="black", command=self.show_login_screen).pack()