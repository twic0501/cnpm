# src/views/gui_app.py
import customtkinter as ctk
from tkinter import messagebox, simpledialog
from src.controllers.auth_controller import AuthController
from src.controllers.booking_controller import BookingController
from src.controllers.admin_controller import AdminController
from src.views.styles import *
from src.utils.image_loader import load_local_image
import datetime
import random

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

class HotelGui(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # 1. Cấu hình cửa sổ chính
        self.title("Noizee Hotel & Resort System")
        self.geometry("1280x850")
        self.configure(fg_color=COLOR_BG)
        
        # 2. Khởi tạo Controllers
        self.auth_ctrl = AuthController()
        self.book_ctrl = BookingController()
        self.admin_ctrl = AdminController()
        
        # Biến tìm kiếm
        self.search_check_in = ctk.StringVar()
        self.search_check_out = ctk.StringVar()
        self.search_class = ctk.StringVar(value="All Classes")
        
        # 3. Container chính
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True)
        
        # Mặc định vào Trang chủ
        self.show_home_screen()

    def clear_screen(self):
        """Xóa widget cũ để chuyển màn hình"""
        for widget in self.main_container.winfo_children():
            widget.destroy()

    # ========================================================
    # 1. HOME SCREEN (GUEST / MEMBER / STAFF / ADMIN)
    # ========================================================
    def show_home_screen(self):
        self.clear_screen()
        
        # NAVBAR
        nav = ctk.CTkFrame(self.main_container, height=70, fg_color=COLOR_WHITE, corner_radius=0)
        nav.pack(fill="x", side="top")
        ctk.CTkLabel(nav, text="NOIZEE HOTEL", font=FONT_H1, text_color=COLOR_PRIMARY).pack(side="left", padx=40)
        
        current_user = self.auth_ctrl.current_user
        
        if current_user:
            # Nút Đăng xuất
            ctk.CTkButton(nav, text="Sign Out", fg_color="transparent", text_color=COLOR_RED, width=80, 
                          command=self.logout_action).pack(side="right", padx=10)
            
            # Phân quyền hiển thị nút chức năng
            role = current_user.role
            if role == 'Member':
                ctk.CTkButton(nav, text=f"👤 {current_user.full_name}", fg_color="transparent", text_color=COLOR_TEXT, font=FONT_BTN,
                              command=self.show_profile_screen).pack(side="right", padx=5)
            elif role == 'Staff':
                ctk.CTkButton(nav, text="⚡ STAFF DASHBOARD", fg_color=COLOR_SECONDARY, text_color="white", font=FONT_BTN,
                              command=self.show_staff_dashboard).pack(side="right", padx=20)
                ctk.CTkLabel(nav, text=f"Staff: {current_user.full_name}", font=FONT_SMALL, text_color="gray").pack(side="right", padx=10)
            elif role == 'Admin':
                ctk.CTkButton(nav, text="👑 ADMIN CONTROL", fg_color="#111827", text_color="white", font=FONT_BTN, hover_color="#374151",
                              command=self.show_admin_dashboard).pack(side="right", padx=20)
                ctk.CTkLabel(nav, text=f"Admin: {current_user.full_name}", font=FONT_SMALL, text_color="gray").pack(side="right", padx=10)
        else:
            # Guest
            ctk.CTkButton(nav, text="Register", fg_color=COLOR_PRIMARY, font=FONT_BTN, width=100, command=self.show_register_screen).pack(side="right", padx=20)
            ctk.CTkButton(nav, text="Login", fg_color="transparent", text_color=COLOR_TEXT, width=80, command=self.show_login_screen).pack(side="right")

        # CONTENT SCROLL
        content = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent")
        content.pack(fill="both", expand=True)
        
        # BANNER & SEARCH
        banner_container = ctk.CTkFrame(content, fg_color="transparent")
        banner_container.pack(fill="x", padx=40, pady=20)
        
        banner_img = load_local_image("banner.jpg", size=(1200, 300))
        if banner_img:
            ctk.CTkLabel(banner_container, text="", image=banner_img, corner_radius=10).pack()
            
            # Search Bar Floating
            search_frame = ctk.CTkFrame(banner_container, fg_color=COLOR_WHITE, corner_radius=15, height=80)
            search_frame.place(relx=0.5, rely=0.85, anchor="center", relwidth=0.8)
            
            ctk.CTkLabel(search_frame, text="Check-in", font=FONT_SMALL, text_color="gray").place(relx=0.05, rely=0.2)
            ctk.CTkEntry(search_frame, textvariable=self.search_check_in, placeholder_text="YYYY-MM-DD", border_width=0, fg_color="#f9f9f9").place(relx=0.05, rely=0.5, relwidth=0.2)
            
            ctk.CTkLabel(search_frame, text="Check-out", font=FONT_SMALL, text_color="gray").place(relx=0.3, rely=0.2)
            ctk.CTkEntry(search_frame, textvariable=self.search_check_out, placeholder_text="YYYY-MM-DD", border_width=0, fg_color="#f9f9f9").place(relx=0.3, rely=0.5, relwidth=0.2)
            
            ctk.CTkLabel(search_frame, text="Class", font=FONT_SMALL, text_color="gray").place(relx=0.55, rely=0.2)
            ctk.CTkComboBox(search_frame, values=["All Classes", "Standard", "Deluxe", "Suite"], variable=self.search_class, border_width=0, fg_color="#f9f9f9").place(relx=0.55, rely=0.5, relwidth=0.2)
            
            ctk.CTkButton(search_frame, text="SEARCH", fg_color=COLOR_PRIMARY, font=FONT_BTN, 
                          command=self.perform_search).place(relx=0.8, rely=0.3, relwidth=0.15, relheight=0.4)

        # ROOM LIST GRID
        rooms = self.book_ctrl.search_rooms(self.search_check_in.get(), self.search_check_out.get(), self.search_class.get())
        
        ctk.CTkLabel(content, text=f"Available Rooms ({len(rooms)})", font=FONT_H1, text_color=COLOR_TEXT).pack(pady=(40, 10), anchor="w", padx=40)
        grid_frame = ctk.CTkFrame(content, fg_color="transparent")
        grid_frame.pack(fill="both", padx=40, pady=10)
        
        for i, room in enumerate(rooms):
            col = i % 3; row = i // 3
            card = ctk.CTkFrame(grid_frame, fg_color=COLOR_WHITE, corner_radius=15)
            card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            
            # Logic Ảnh
            img_index = (i % 6) + 1
            img_obj = load_local_image(f"room-{img_index}.jpg", size=(340, 200))
            if img_obj: ctk.CTkLabel(card, text="", image=img_obj, corner_radius=15).pack(pady=10, padx=10)
            
            ctk.CTkLabel(card, text=room.get('Type_Name', '').upper(), font=("Arial", 10, "bold"), text_color="gray").pack(anchor="w", padx=20)
            ctk.CTkLabel(card, text=f"PHÒNG {room['Room_Num']}", font=FONT_H2, text_color=COLOR_TEXT).pack(anchor="w", padx=20)
            ctk.CTkLabel(card, text=f"{int(room['Overnight_price']):,} VND", font=FONT_H2, text_color=COLOR_PRIMARY).pack(anchor="w", padx=20, pady=5)
            
            ctk.CTkButton(card, text="XEM & ĐẶT NGAY", fg_color=COLOR_PRIMARY, font=FONT_BTN, height=40,
                          command=lambda r=room['Room_Num']: self.show_room_detail(r)).pack(fill="x", padx=20, pady=20)

        grid_frame.grid_columnconfigure((0,1,2), weight=1)

    def perform_search(self): self.show_home_screen()
    def logout_action(self): self.auth_ctrl.logout(); self.show_home_screen()

    # ========================================================
    # 2. ROOM DETAIL & BOOKING FLOW
    # ========================================================
    def show_room_detail(self, room_num):
        self.clear_screen()
        detail = self.book_ctrl.get_room_detail(room_num)
        
        # Header Back
        nav = ctk.CTkFrame(self.main_container, height=50, fg_color="transparent"); nav.pack(fill="x", padx=40, pady=10)
        ctk.CTkButton(nav, text="← Back to list", fg_color="transparent", text_color=COLOR_TEXT, width=80, anchor="w", command=self.show_home_screen).pack(side="left")

        # Content Grid
        content = ctk.CTkFrame(self.main_container, fg_color=COLOR_WHITE, corner_radius=20); content.pack(fill="both", expand=True, padx=40, pady=(0, 40))
        content.grid_columnconfigure(0, weight=6); content.grid_columnconfigure(1, weight=4) 

        # Left Image
        try:
            r_idx = int(room_num[-1]) if room_num[-1].isdigit() else 1
            if r_idx == 0: r_idx = 6
            r_idx = (r_idx % 6) + 1 if r_idx > 6 else r_idx
            img_name = f"room-{r_idx}.jpg"
        except: img_name = "room-1.jpg"
        img_obj = load_local_image(img_name, size=(700, 500))
        if img_obj: ctk.CTkLabel(content, text="", image=img_obj, corner_radius=20).grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        # Right Info
        info = ctk.CTkFrame(content, fg_color="transparent"); info.grid(row=0, column=1, sticky="ns", padx=30, pady=40)
        ctk.CTkLabel(info, text=detail.get('Type_Name', '').upper(), font=("Arial", 12, "bold"), text_color=COLOR_SECONDARY).pack(anchor="w")
        ctk.CTkLabel(info, text=f"Phòng {detail['Room_Num']}", font=("Arial", 36, "bold"), text_color=COLOR_TEXT).pack(anchor="w", pady=(5,10))
        
        meta = ctk.CTkFrame(info, fg_color="transparent"); meta.pack(anchor="w", pady=10)
        ctk.CTkLabel(meta, text=f"👥 {detail.get('maxGuests', 2)} Guests", font=FONT_BODY, text_color="gray").pack(side="left", padx=(0,15))
        ctk.CTkLabel(meta, text="✅ Available", font=FONT_BODY, text_color=COLOR_GREEN, width=100, fg_color="#dcfce7", corner_radius=5).pack(side="left")
        
        desc = f"{detail.get('Description','')}\n\nAmenities:\n{detail.get('Amenities','')}"
        ctk.CTkLabel(info, text=desc, font=FONT_BODY, text_color=COLOR_GRAY_TEXT, justify="left", wraplength=350).pack(anchor="w", pady=20)
        
        price = float(detail.get('Overnight_price', 0))
        ctk.CTkLabel(info, text=f"{int(price):,} VND", font=("Arial", 32, "bold"), text_color=COLOR_PRIMARY).pack(anchor="w")
        
        # Action Box
        box = ctk.CTkFrame(info, fg_color="#f8fafc", border_width=1, border_color="#e2e8f0", corner_radius=15); box.pack(fill="x", pady=30, ipady=10)
        if self.auth_ctrl.current_user:
            ctk.CTkLabel(box, text="Ready to vacation?", font=FONT_BTN, text_color=COLOR_TEXT).pack(pady=(15,5))
            ctk.CTkButton(box, text="BOOK THIS ROOM", fg_color=COLOR_PRIMARY, font=("Arial", 14, "bold"), height=45, width=250,
                          command=lambda: self.show_confirm_booking_info(detail)).pack(pady=10)
        else:
            ctk.CTkLabel(box, text="🔒 Please login to book.", font=FONT_BODY, text_color=COLOR_TEXT).pack(pady=(15,10))
            ctk.CTkButton(box, text="Login / Register", fg_color=COLOR_SECONDARY, font=("Arial", 14, "bold"), height=45, width=250,
                          command=self.show_login_screen).pack(pady=10)

    def show_confirm_booking_info(self, room_detail):
        self.clear_screen()
        user = self.auth_ctrl.current_user
        d_in = self.search_check_in.get() or str(datetime.date.today())
        d_out = self.search_check_out.get() or str(datetime.date.today() + datetime.timedelta(days=1))
        
        price = float(room_detail['Overnight_price'])
        deposit = price * 0.5
        
        card = ctk.CTkFrame(self.main_container, fg_color=COLOR_WHITE, width=800, corner_radius=20); card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="Secure Payment", font=("Arial", 26, "bold"), text_color=COLOR_TEXT).pack(pady=20)
        
        summary = ctk.CTkFrame(card, fg_color="#eff6ff", corner_radius=15, border_width=1, border_color="#dbeafe"); summary.pack(fill="x", padx=50, pady=10)
        ctk.CTkLabel(summary, text="Booking Summary", font=FONT_BTN, text_color=COLOR_PRIMARY).pack(anchor="w", padx=20, pady=(15,5))
        ctk.CTkLabel(summary, text=f"Room: {room_detail.get('Type_Name')} ({room_detail['Room_Num']})", font=FONT_BODY, text_color=COLOR_TEXT).pack(anchor="w", padx=20)
        ctk.CTkLabel(summary, text=f"Total Deposit: {int(deposit):,} VND", font=("Arial", 14, "bold"), text_color=COLOR_RED).pack(anchor="w", padx=20, pady=(5,15))
        
        form = ctk.CTkFrame(card, fg_color="transparent"); form.pack(fill="x", padx=50)
        ctk.CTkLabel(form, text="Full Name", font=FONT_SMALL, text_color="gray").pack(anchor="w"); e_name = ctk.CTkEntry(form, width=700, height=40); e_name.pack(pady=(0, 15)); e_name.insert(0, user.full_name)
        
        row = ctk.CTkFrame(form, fg_color="transparent"); row.pack(fill="x")
        col1 = ctk.CTkFrame(row, fg_color="transparent"); col1.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkLabel(col1, text="Phone", font=FONT_SMALL, text_color="gray").pack(anchor="w"); e_phone = ctk.CTkEntry(col1, height=40); e_phone.pack(fill="x"); e_phone.insert(0, user.phone or "")
        
        col2 = ctk.CTkFrame(row, fg_color="transparent"); col2.pack(side="left", fill="x", expand=True, padx=(10, 0))
        ctk.CTkLabel(col2, text="Email", font=FONT_SMALL, text_color="gray").pack(anchor="w"); e_mail = ctk.CTkEntry(col2, height=40); e_mail.pack(fill="x"); e_mail.insert(0, user.email)
        
        btns = ctk.CTkFrame(card, fg_color="transparent"); btns.pack(pady=40)
        ctk.CTkButton(btns, text="Back", fg_color="white", border_width=1, border_color="#d1d5db", text_color=COLOR_TEXT, width=120, height=40, command=lambda: self.show_room_detail(room_detail['Room_Num'])).pack(side="left", padx=10)
        ctk.CTkButton(btns, text="Confirm & Continue", fg_color=COLOR_PRIMARY, width=200, height=40, font=("Arial", 13, "bold"), command=lambda: self.show_payment_qr(room_detail, d_in, d_out)).pack(side="left", padx=10)

    def show_payment_qr(self, room_detail, d_in, d_out):
        self.clear_screen()
        user = self.auth_ctrl.current_user
        
        card = ctk.CTkFrame(self.main_container, fg_color=COLOR_WHITE, width=600, corner_radius=20); card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="Secure Payment", font=("Arial", 26, "bold"), text_color=COLOR_TEXT).pack(pady=20)
        
        status = ctk.CTkFrame(card, fg_color="#ecfdf5", height=50, corner_radius=8); status.pack(fill="x", padx=50, pady=10)
        ctk.CTkLabel(status, text="✔ Guest info saved", font=FONT_BODY, text_color=COLOR_GREEN).place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(card, text="Scan QR Code via Banking App", text_color="gray").pack(pady=10)
        qr_border = ctk.CTkFrame(card, fg_color="transparent", border_width=4, border_color=COLOR_PRIMARY, corner_radius=15); qr_border.pack(pady=10)
        ctk.CTkFrame(qr_border, fg_color="black", width=200, height=200, corner_radius=10).pack(padx=5, pady=5)
        ctk.CTkLabel(card, text=f"Memo: BOOK{room_detail['Room_Num']} {user.user_id}", font=("Consolas", 14, "bold"), text_color=COLOR_TEXT).pack(pady=10)
        
        btns = ctk.CTkFrame(card, fg_color="transparent"); btns.pack(pady=30)
        ctk.CTkButton(btns, text="Back", fg_color="white", border_width=1, border_color="#d1d5db", text_color=COLOR_TEXT, width=120, height=40, command=lambda: self.show_confirm_booking_info(room_detail)).pack(side="left", padx=10)
        ctk.CTkButton(btns, text="✔ I Have Transferred", fg_color=COLOR_PRIMARY, width=200, height=40, font=("Arial", 13, "bold"), command=lambda: self.finalize_booking(user, room_detail, d_in, d_out)).pack(side="left", padx=10)

    def finalize_booking(self, user, room, d_in, d_out):
        success, msg = self.book_ctrl.create_booking(user.user_id, room['Room_Num'], d_in, d_out)
        if success: messagebox.showinfo("Success", f"Transaction Completed!\nID: {msg}"); self.show_home_screen()
        else: messagebox.showerror("Error", msg)

    # ========================================================
    # 3. STAFF DASHBOARD
    # ========================================================
    def show_staff_dashboard(self):
        self.clear_screen()
        nav = ctk.CTkFrame(self.main_container, height=60, fg_color=COLOR_WHITE); nav.pack(fill="x")
        ctk.CTkButton(nav, text="← Back Home", fg_color="transparent", text_color=COLOR_TEXT, command=self.show_home_screen).pack(side="left", padx=20)
        ctk.CTkLabel(nav, text="FRONT DESK AREA", font=FONT_H2, text_color=COLOR_PRIMARY).pack(side="left", padx=10)
        
        tabs = ctk.CTkTabview(self.main_container, fg_color="transparent"); tabs.pack(fill="both", expand=True, padx=20, pady=10)
        tabs.add("Reservations"); tabs.add("Room Map & Walk-in")
        self.render_reservation_table(tabs.tab("Reservations"))
        self.render_room_map(tabs.tab("Room Map & Walk-in"))

    def render_reservation_table(self, parent):
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent"); scroll.pack(fill="both", expand=True)
        # Header
        head = ctk.CTkFrame(scroll, fg_color=COLOR_PRIMARY, height=40); head.pack(fill="x", pady=(0,10))
        for t in ["ID", "GUEST", "ROOM", "STATUS", "ACTION"]:
            f = ctk.CTkFrame(head, fg_color="transparent"); f.pack(side="left", fill="both", expand=True)
            ctk.CTkLabel(f, text=t, text_color="white", font=("Arial",12,"bold")).place(relx=0.5, rely=0.5, anchor="center")
        
        bookings = self.book_ctrl.get_all_bookings_for_staff()
        for b in bookings:
            row = ctk.CTkFrame(scroll, fg_color=COLOR_WHITE, height=50); row.pack(fill="x", pady=2)
            for val in [b['Booking_ID'], b['Full_Name'], f"P{b['Room_Num']}", b['Status_Book']]:
                f = ctk.CTkFrame(row, fg_color="transparent"); f.pack(side="left", fill="both", expand=True)
                ctk.CTkLabel(f, text=str(val), text_color=COLOR_TEXT).place(relx=0.5, rely=0.5, anchor="center")
            
            act = ctk.CTkFrame(row, fg_color="transparent"); act.pack(side="left", fill="both", expand=True)
            if b['Status_Book'] == 'Confirmed':
                ctk.CTkButton(act, text="Check-in", width=80, fg_color=COLOR_GREEN, command=lambda x=b['Booking_ID']: self.handle_staff_action(x,'checkin')).place(relx=0.5, rely=0.5, anchor="center")
            elif b['Status_Book'] == 'Checked_in':
                ctk.CTkButton(act, text="Check-out", width=80, fg_color=COLOR_PRIMARY, command=lambda x=b['Booking_ID']: self.handle_staff_action(x,'checkout')).place(relx=0.5, rely=0.5, anchor="center")

    def render_room_map(self, parent):
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent"); scroll.pack(fill="both", expand=True, padx=20, pady=20)
        rooms = self.book_ctrl.get_room_status_map()
        for i, r in enumerate(rooms):
            st = r['Current_Status']
            color = COLOR_GREEN if st=='Available' else (COLOR_RED if st=='Occupied' else "gray")
            card = ctk.CTkFrame(scroll, fg_color=COLOR_WHITE, border_width=2, border_color=color, corner_radius=15)
            card.grid(row=i//3, column=i%3, padx=15, pady=15, sticky="nsew", ipady=10)
            ctk.CTkLabel(card, text=f"Room {r['Room_Num']}", font=("Arial",16,"bold")).pack(pady=15)
            ctk.CTkLabel(card, text=st, text_color=color, font=("Arial",12,"bold")).pack()
            if st=='Available': 
                ctk.CTkButton(card, text="Walk-in", fg_color=COLOR_WHITE, text_color=COLOR_PRIMARY, border_width=1, command=lambda d=r: self.show_walkin_modal(d)).pack(pady=10)
        scroll.grid_columnconfigure((0,1,2), weight=1)

    def show_walkin_modal(self, r):
        modal = ctk.CTkToplevel(self); modal.title("Walk-in"); modal.geometry("400x400")
        modal.transient(self); modal.grab_set()
        ctk.CTkLabel(modal, text=f"Walk-in Room {r['Room_Num']}", font=FONT_H2).pack(pady=20)
        e_n = ctk.CTkEntry(modal, placeholder_text="Guest Name"); e_n.pack(pady=5)
        e_p = ctk.CTkEntry(modal, placeholder_text="Phone"); e_p.pack(pady=5)
        e_m = ctk.CTkEntry(modal, placeholder_text="Price"); e_m.pack(pady=5); e_m.insert(0, str(int(r['Overnight_price'])))
        def confirm():
            ok, msg = self.book_ctrl.process_walkin(e_n.get(), e_p.get(), r['Room_Num'], e_m.get())
            if ok: messagebox.showinfo("Done", msg); modal.destroy(); self.show_staff_dashboard()
            else: messagebox.showerror("Error", msg)
        ctk.CTkButton(modal, text="Confirm", fg_color=COLOR_PRIMARY, command=confirm).pack(pady=20)

    def handle_staff_action(self, bid, act):
        if act=='checkin': self.book_ctrl.check_in_guest(bid)
        elif act=='checkout': self.book_ctrl.check_out_guest(bid)
        self.show_staff_dashboard()

    # ========================================================
    # 4. ADMIN DASHBOARD
    # ========================================================
    def show_admin_dashboard(self):
        self.clear_screen()
        
        # --- 1. HEADER ---
        header = ctk.CTkFrame(self.main_container, height=60, fg_color=COLOR_WHITE, corner_radius=0)
        header.pack(fill="x")
        
        # Nút Back nhỏ gọn
        ctk.CTkButton(header, text="⬅ Exit", fg_color="transparent", text_color="gray", width=60, 
                      command=self.show_home_screen).pack(side="left", padx=20)
        
        # Title có vạch đỏ điểm nhấn giống ảnh
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left")
        ctk.CTkFrame(title_frame, width=5, height=24, fg_color=COLOR_RED).pack(side="left", padx=(0, 10)) # Vạch đỏ
        ctk.CTkLabel(title_frame, text="Admin Dashboard", font=("Arial", 22, "bold"), text_color=COLOR_TEXT).pack(side="left")

        # Admin Badge
        user = self.auth_ctrl.current_user
        ctk.CTkLabel(header, text=f"{user.full_name} (ADMIN)", font=("Arial", 12, "bold"), text_color="gray").pack(side="right", padx=30)

        # --- 2. MAIN SCROLL VIEW ---
        # Dùng scroll để lướt nếu nội dung dài
        main_scroll = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent")
        main_scroll.pack(fill="both", expand=True)

        # --- 3. STATS CARDS (Top Row) ---
        stats = self.admin_ctrl.get_statistics()
        
        stats_container = ctk.CTkFrame(main_scroll, fg_color="transparent")
        stats_container.pack(fill="x", padx=40, pady=20)
        stats_container.grid_columnconfigure((0, 1, 2), weight=1)

        # Helper tạo Card thống kê
        def draw_stat_card(col, title, value, unit, icon, bg_color, text_color, sub_color):
            card = ctk.CTkFrame(stats_container, fg_color=bg_color, height=140, corner_radius=15)
            card.grid(row=0, column=col, sticky="ew", padx=10)
            card.pack_propagate(False) # Giữ cố định chiều cao
            
            # Icon góc phải
            ctk.CTkLabel(card, text=icon, font=("Arial", 30), text_color=sub_color).place(relx=0.9, rely=0.2, anchor="ne")
            
            # Nội dung
            ctk.CTkLabel(card, text=title, font=("Arial", 12, "bold"), text_color=sub_color).pack(anchor="w", padx=25, pady=(35, 5))
            
            val_frame = ctk.CTkFrame(card, fg_color="transparent")
            val_frame.pack(anchor="w", padx=25)
            ctk.CTkLabel(val_frame, text=value, font=("Arial", 32, "bold"), text_color=text_color).pack(side="left")
            if unit:
                ctk.CTkLabel(val_frame, text=unit, font=("Arial", 14, "bold"), text_color=sub_color).pack(side="left", padx=5, pady=(10,0))

        # Card 1: Revenue (Màu xanh đậm)
        draw_stat_card(0, "TOTAL REVENUE", f"{int(stats['revenue']):,}", "VND", "💰", COLOR_PRIMARY, "white", "#93c5fd")
        
        # Card 2: Bookings (Trắng)
        draw_stat_card(1, "TOTAL BOOKINGS", str(stats['bookings']), "", "📅", COLOR_WHITE, COLOR_TEXT, "gray")
        
        # Card 3: Members/Users (Trắng) - Lấy số lượng user
        user_count = len(self.admin_ctrl.get_all_users())
        draw_stat_card(2, "MEMBERS", str(user_count), "", "👥", COLOR_WHITE, COLOR_TEXT, "gray")

        # --- 4. CONTENT GRID (SPLIT LAYOUT) ---
        content_grid = ctk.CTkFrame(main_scroll, fg_color="transparent")
        content_grid.pack(fill="both", expand=True, padx=40, pady=10)
        content_grid.grid_columnconfigure(0, weight=7) # Cột Trái to (Room)
        content_grid.grid_columnconfigure(1, weight=3) # Cột Phải nhỏ (User)

        # === LEFT COLUMN: ROOM MANAGEMENT ===
        left_col = ctk.CTkFrame(content_grid, fg_color=COLOR_WHITE, corner_radius=15)
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 20))
        
        ctk.CTkLabel(left_col, text="Room Price & Status Management", font=("Arial", 16, "bold"), text_color=COLOR_TEXT).pack(anchor="w", padx=20, pady=20)
        
        # Table Header
        header_row = ctk.CTkFrame(left_col, fg_color="#f9fafb", height=40, corner_radius=5)
        header_row.pack(fill="x", padx=20, pady=(0, 10))
        
        ctk.CTkLabel(header_row, text="ROOM", font=("Arial", 11, "bold"), text_color="gray", width=100).pack(side="left", padx=10)
        ctk.CTkLabel(header_row, text="PRICE (VND)", font=("Arial", 11, "bold"), text_color="gray", width=120).pack(side="left", padx=10)
        ctk.CTkLabel(header_row, text="STATUS", font=("Arial", 11, "bold"), text_color="gray", width=120).pack(side="left", padx=10)
        ctk.CTkLabel(header_row, text="ACTION", font=("Arial", 11, "bold"), text_color="gray", width=80).pack(side="right", padx=20)

        # Room List Rows
        rooms = self.admin_ctrl.get_all_rooms_admin()
        
        # Dùng scroll riêng cho list phòng nếu quá dài
        room_scroll = ctk.CTkScrollableFrame(left_col, fg_color="transparent", height=400)
        room_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 20))

        for r in rooms:
            row = ctk.CTkFrame(room_scroll, fg_color="transparent", height=50)
            row.pack(fill="x", pady=5)
            
            # Cột 1: Tên phòng & Loại
            info_box = ctk.CTkFrame(row, fg_color="transparent", width=100)
            info_box.pack(side="left", padx=10)
            ctk.CTkLabel(info_box, text=f"P.{r['Room_Num']}", font=("Arial", 14, "bold"), text_color=COLOR_TEXT).pack(anchor="w")
            ctk.CTkLabel(info_box, text=r['Type_Name'].lower(), font=("Arial", 11), text_color="gray").pack(anchor="w")

            # Cột 2: Giá (Input Entry để sửa)
            price_var = ctk.StringVar(value=str(int(r['Overnight_price'])))
            entry_price = ctk.CTkEntry(row, textvariable=price_var, width=120, border_color="#e5e7eb", text_color=COLOR_PRIMARY, font=("Arial", 13, "bold"))
            entry_price.pack(side="left", padx=10)

            # Cột 3: Trạng thái (ComboBox)
            status_var = ctk.StringVar(value=r['Status_room'])
            combo_status = ctk.CTkComboBox(row, values=["Active", "Maintenance"], variable=status_var, width=130, 
                                           fg_color="white", text_color=COLOR_TEXT, border_color="#e5e7eb")
            combo_status.pack(side="left", padx=10)

            # Cột 4: Nút Save (Update)
            # Lưu ý: Dùng lambda để bắt biến tại thời điểm click
            ctk.CTkButton(row, text="Update", width=80, fg_color="#dbeafe", text_color=COLOR_PRIMARY, hover_color="#bfdbfe",
                          command=lambda num=r['Room_Num'], p=price_var, s=status_var: self.admin_quick_update(num, p, s)).pack(side="right", padx=10)
            
            # Đường kẻ mờ phân cách
            ctk.CTkFrame(room_scroll, height=1, fg_color="#f3f4f6").pack(fill="x", pady=2)

        # === RIGHT COLUMN: USER MANAGEMENT ===
        right_col = ctk.CTkFrame(content_grid, fg_color=COLOR_WHITE, corner_radius=15)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(0, 0))
        
        ctk.CTkLabel(right_col, text="User Management", font=("Arial", 16, "bold"), text_color=COLOR_TEXT).pack(anchor="w", padx=20, pady=20)
        
        user_scroll = ctk.CTkScrollableFrame(right_col, fg_color="transparent")
        user_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 20))

        users = self.admin_ctrl.get_all_users()
        for u in users:
            u_card = ctk.CTkFrame(user_scroll, fg_color="#f9fafb", corner_radius=10)
            u_card.pack(fill="x", pady=5)
            
            # Avatar & Info
            ctk.CTkLabel(u_card, text="👤", font=("Arial", 20)).pack(side="left", padx=10)
            
            info = ctk.CTkFrame(u_card, fg_color="transparent")
            info.pack(side="left", pady=10)
            ctk.CTkLabel(info, text=u['Full_Name'], font=("Arial", 13, "bold"), text_color=COLOR_TEXT).pack(anchor="w")
            ctk.CTkLabel(info, text=f"@{u['Name_Role']}", font=("Arial", 10), text_color="gray").pack(anchor="w")
            
            # Action
            if u['Name_Role'] != 'Admin':
                ctk.CTkButton(u_card, text="Delete", width=50, height=25, fg_color="#fee2e2", text_color=COLOR_RED, hover_color="#fecaca",
                              command=lambda uid=u['User_ID']: self.admin_delete_user(uid)).pack(side="right", padx=10)
            else:
                 ctk.CTkLabel(u_card, text="You", font=("Arial", 10, "bold"), text_color=COLOR_GREEN, fg_color="#dcfce7", corner_radius=5).pack(side="right", padx=10)

    # Hàm xử lý Update nhanh (Nút Update trên mỗi dòng)
    def admin_quick_update(self, room_num, price_var, status_var):
        try:
            new_price = float(price_var.get())
            new_status = status_var.get()
            
            # Gọi 2 hàm update
            self.admin_ctrl.update_room_price(room_num, new_price)
            self.admin_ctrl.update_room_status(room_num, new_status)
            
            messagebox.showinfo("Saved", f"Room {room_num} updated successfully!")
            # Không cần reload toàn trang để trải nghiệm mượt mà, 
            # nhưng nếu muốn chắc chắn data sync thì gọi self.show_admin_dashboard()
        except ValueError:
            messagebox.showerror("Error", "Price must be a number")

    def admin_delete_user(self, uid):
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to remove user {uid}?"):
            self.admin_ctrl.delete_user(uid)
            self.show_admin_dashboard() # Reload list

    # ========================================================
    # 5. USER PROFILE & AUTH
    # ========================================================
    def show_profile_screen(self):
        self.clear_screen()
        user = self.auth_ctrl.current_user
        nav = ctk.CTkFrame(self.main_container, height=50, fg_color="transparent"); nav.pack(fill="x", padx=40, pady=10)
        ctk.CTkButton(nav, text="← Back", fg_color="transparent", text_color=COLOR_TEXT, width=80, anchor="w", command=self.show_home_screen).pack(side="left")
        
        body = ctk.CTkFrame(self.main_container, fg_color="transparent"); body.pack(fill="both", expand=True, padx=40)
        body.grid_columnconfigure(0, weight=3); body.grid_columnconfigure(1, weight=7)
        
        left = ctk.CTkFrame(body, fg_color=COLOR_WHITE, corner_radius=15); left.grid(row=0, column=0, sticky="nsew", padx=(0,20), pady=10)
        ctk.CTkLabel(left, text="PROFILE", font=FONT_H2, text_color=COLOR_PRIMARY).pack(pady=20)
        ctk.CTkLabel(left, text=user.full_name, font=("Arial",18,"bold")).pack()
        ctk.CTkLabel(left, text=f"\nEmail: {user.email}\nPhone: {user.phone}", justify="left", text_color="gray").pack(pady=20)
        
        right = ctk.CTkFrame(body, fg_color=COLOR_WHITE, corner_radius=15); right.grid(row=0, column=1, sticky="nsew", pady=10)
        ctk.CTkLabel(right, text="HISTORY", font=FONT_H2).pack(anchor="w", padx=20, pady=20)
        scroll = ctk.CTkScrollableFrame(right, fg_color="transparent"); scroll.pack(fill="both", expand=True, padx=20)
        
        hists = self.book_ctrl.get_user_history(user.user_id)
        if not hists: ctk.CTkLabel(scroll, text="No bookings.", text_color="gray").pack()
        for h in hists:
            row = ctk.CTkFrame(scroll, fg_color="#f9fafb"); row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=f"P{h['Room_Num']} | {h['Check_in']} | {h['Status_Book']}", text_color=COLOR_TEXT).pack(side="left", padx=10, pady=10)

    def show_login_screen(self):
        self.clear_screen(); ctk.CTkButton(self.main_container, text="← Home", fg_color="transparent", text_color=COLOR_TEXT, command=self.show_home_screen).place(x=20, y=20)
        card = ctk.CTkFrame(self.main_container, fg_color=COLOR_WHITE, width=400); card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="LOGIN", font=FONT_H1, text_color=COLOR_PRIMARY).pack(pady=20)
        e_m = ctk.CTkEntry(card, placeholder_text="Email", width=300); e_m.pack(pady=10)
        e_p = ctk.CTkEntry(card, placeholder_text="Password", show="*", width=300); e_p.pack(pady=10)
        ctk.CTkButton(card, text="Forgot Password?", fg_color="transparent", text_color=COLOR_SECONDARY, hover=False, command=self.show_forgot_password).pack()
        def handle():
            if self.auth_ctrl.login(e_m.get(), e_p.get())[0]: self.show_home_screen()
            else: messagebox.showerror("Error", "Login failed")
        ctk.CTkButton(card, text="LOGIN", width=300, fg_color=COLOR_PRIMARY, command=handle).pack(pady=20)
        ctk.CTkButton(card, text="Create Account", fg_color="transparent", text_color="gray", command=self.show_register_screen).pack()

    def show_forgot_password(self):
        self.clear_screen(); card = ctk.CTkFrame(self.main_container, fg_color=COLOR_WHITE, width=400); card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="RESET PASS", font=FONT_H1).pack(pady=20)
        e_e = ctk.CTkEntry(card, placeholder_text="Email", width=300); e_e.pack(pady=10)
        def send():
            if self.auth_ctrl.check_email_exist(e_e.get()):
                self.otp = str(random.randint(1000,9999)); self.tmp_email=e_e.get(); messagebox.showinfo("OTP", f"Code: {self.otp}"); 
                for w in card.winfo_children(): w.destroy()
                verify_step()
            else: messagebox.showerror("Error","Email not found")
        def verify_step():
            ctk.CTkLabel(card, text="VERIFY", font=FONT_H1).pack(pady=20)
            e_o = ctk.CTkEntry(card, placeholder_text="OTP"); e_o.pack(pady=5)
            e_n = ctk.CTkEntry(card, placeholder_text="New Pass"); e_n.pack(pady=5)
            def conf():
                if e_o.get()==self.otp: 
                    self.auth_ctrl.update_password(self.tmp_email, e_n.get()); messagebox.showinfo("Done","Pass changed"); self.show_login_screen()
                else: messagebox.showerror("Error","Wrong OTP")
            ctk.CTkButton(card, text="CHANGE", command=conf).pack(pady=20)
        ctk.CTkButton(card, text="SEND OTP", width=300, command=send).pack(pady=20)
        ctk.CTkButton(card, text="Back", fg_color="transparent", command=self.show_login_screen).pack()

    def show_register_screen(self):
        self.clear_screen(); ctk.CTkButton(self.main_container, text="← Back", fg_color="transparent", text_color=COLOR_TEXT, command=self.show_login_screen).place(x=20, y=20)
        card = ctk.CTkFrame(self.main_container, fg_color=COLOR_WHITE, width=400); card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="REGISTER", font=FONT_H1, text_color=COLOR_SECONDARY).pack(pady=20)
        e_n = ctk.CTkEntry(card, placeholder_text="Name", width=300); e_n.pack(pady=5)
        e_m = ctk.CTkEntry(card, placeholder_text="Email", width=300); e_m.pack(pady=5)
        e_p = ctk.CTkEntry(card, placeholder_text="Pass", show="*", width=300); e_p.pack(pady=5)
        e_ph = ctk.CTkEntry(card, placeholder_text="Phone", width=300); e_ph.pack(pady=5)
        def handle():
            ok, msg = self.auth_ctrl.register(e_n.get(), e_m.get(), e_p.get(), e_ph.get())
            if ok: messagebox.showinfo("Success", msg); self.show_login_screen()
            else: messagebox.showerror("Error", msg)
        ctk.CTkButton(card, text="REGISTER", width=300, fg_color=COLOR_SECONDARY, command=handle).pack(pady=20)