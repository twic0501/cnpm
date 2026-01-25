# src/views/console_ui.py
from controllers.auth_controller import AuthController
from controllers.booking_controller import BookingController
from controllers.admin_controller import AdminController
import sys
import time
import random

class ConsoleApp:
    def __init__(self):
        self.auth_ctrl = AuthController()
        self.book_ctrl = BookingController()
        self.admin_ctrl = AdminController()

    def show_main_menu(self):
        print("\n" + "█"*50)
        print("██   NOIZEE HOTEL & RESORT - BOOKING SYSTEM   ██")
        print("█"*50)
        
        user = self.auth_ctrl.current_user
        if user:
            print(f"👤  Xin chào: {user.full_name}")
            print(f"🔰  Vai trò: {user.role.upper()}")
            print("-" * 50)
            print("1. 🏨  Tìm & Đặt phòng (Booking)")
            print("2. 👤  My Profile (Lịch sử & Thông tin)")
            print("3. 🚪  Đăng xuất")
            
            if user.role in ['Staff', 'Admin']:
                print("\n--- 💼  KHU VỰC NHÂN VIÊN  ---")
                print("4. 📋  Quản lý Đặt phòng (Check-in/Out)")
            
            if user.role == 'Admin':
                print("\n--- 👑  KHU VỰC ADMIN  ---")
                print("5. 👥  Quản lý Người dùng")
                print("6. 🏠  Quản lý Phòng (Giá & Trạng thái)")
                print("7. 📊  Báo cáo Thống kê")
        else:
            print("1. 🔐  Đăng nhập")
            print("2. ✨  Đăng ký thành viên")
            print("3. 🔑  Quên mật khẩu")
            print("4. 👁️  Xem danh sách phòng")
        print("0. ❌  Thoát")

    def run(self):
        while True:
            self.show_main_menu()
            choice = input(">> Nhập lựa chọn của bạn: ")
            
            # ================= GUEST FLOW =================
            if not self.auth_ctrl.current_user:
                if choice == '1': # Login
                    email = input("Email: ")
                    pwd = input("Mật khẩu: ")
                    ok, msg = self.auth_ctrl.login(email, pwd)
                    print(f"--> {msg}")
                
                elif choice == '2': # Register
                    print("\n--- ĐĂNG KÝ THÀNH VIÊN ---")
                    name = input("Họ tên: ")
                    mail = input("Email: ")
                    pwd = input("Mật khẩu: ")
                    phone = input("SĐT: ")
                    ok, msg = self.auth_ctrl.register(name, mail, pwd, phone)
                    print(f"--> {msg}")

                elif choice == '3': # Forgot Pass
                    email = input("Nhập Email đã đăng ký: ")
                    if self.auth_ctrl.check_email_exist(email):
                        otp = str(random.randint(1000, 9999))
                        print(f"✉️  [SYSTEM] OTP gửi về email: {otp}")
                        if input("Nhập OTP: ") == otp:
                            new_pass = input("Nhập mật khẩu mới: ")
                            print(self.auth_ctrl.update_password(email, new_pass)[1])
                        else: print("❌ Sai OTP!")
                    else: print("❌ Email không tồn tại.")

                elif choice == '4': # Xem phòng
                    self.show_room_list_simple()

                elif choice == '0': sys.exit()

            # ================= MEMBER / STAFF / ADMIN FLOW =================
            else:
                role = self.auth_ctrl.current_user.role

                if choice == '1': # BOOKING FLOW (Tìm -> Chi tiết -> Secure Payment)
                    self.handle_booking_process()

                elif choice == '2': # MY PROFILE
                    self.show_user_profile()

                elif choice == '3': # Logout
                    print(self.auth_ctrl.logout())

                # --- STAFF ---
                elif choice == '4' and role in ['Staff', 'Admin']:
                    self.handle_staff_process()

                # --- ADMIN ---
                elif choice == '5' and role == 'Admin':
                    self.handle_admin_users()
                
                elif choice == '6' and role == 'Admin':
                    self.handle_admin_rooms()

                elif choice == '7' and role == 'Admin':
                    self.handle_admin_stats()

                elif choice == '0': sys.exit()

    # ---------------- HÀM HỖ TRỢ (SUB-MENUS) ----------------

    def show_room_list_simple(self):
        rooms = self.book_ctrl.search_rooms()
        print(f"\n--- DANH SÁCH {len(rooms)} PHÒNG ---")
        print(f"{'Phòng':<10} | {'Loại':<15} | {'Giá/Đêm':<15} | {'Khách tối đa'}")
        for r in rooms:
            print(f"{r['Room_Num']:<10} | {r['Type_Name']:<15} | {int(r['Overnight_price']):,<} VND | {r['maxGuests']}")

    def handle_booking_process(self):
        print("\n--- 📅 TÌM PHÒNG ---")
        d_in = input("Ngày Check-in (YYYY-MM-DD): ")
        d_out = input("Ngày Check-out (YYYY-MM-DD): ")
        
        rooms = self.book_ctrl.search_rooms(d_in, d_out)
        if not rooms:
            print("⚠️  Không có phòng trống trong ngày này.")
            return

        print(f"\n✅  TÌM THẤY {len(rooms)} PHÒNG TRỐNG:")
        for r in rooms:
            print(f"- Phòng {r['Room_Num']} ({r['Type_Name']}) - {int(r['Overnight_price']):,} VND")

        while True:
            r_num = input("\n👉 Nhập số phòng để XEM CHI TIẾT (hoặc '0' quay lại): ")
            if r_num == '0': break
            
            # [VIEW DETAIL]
            detail = self.book_ctrl.get_room_detail(r_num)
            if detail:
                print("\n" + "*"*40)
                print(f"🏨  CHI TIẾT PHÒNG {detail['Room_Num']}")
                print("*"*40)
                print(f"Loại phòng: {detail['Type_Name']}")
                print(f"Giá:        {int(detail['Overnight_price']):,} VND / đêm")
                print(f"Sức chứa:   {detail['maxGuests']} người")
                print(f"Mô tả:      {detail['Description']}")
                print(f"Tiện ích:   {detail['Amenities']}")
                print("-" * 40)
                
                action = input("1. 💳 BOOK NOW (Đặt ngay)  |  2. 🔙 Quay lại: ")
                if action == '1':
                    # [SECURE PAYMENT]
                    self.show_secure_payment(detail, d_in, d_out)
                    break # Thoát vòng lặp chọn phòng sau khi book
            else:
                print("❌ Số phòng không hợp lệ.")

    def show_secure_payment(self, room, d_in, d_out):
        user = self.auth_ctrl.current_user
        print("\n" + "🔒"*20)
        print("   SECURE PAYMENT GATEWAY   ")
        print("🔒"*20)
        print("--- THÔNG TIN KHÁCH HÀNG ---")
        print(f"Họ tên:  {user.full_name}")
        print(f"Email:   {user.email}")
        print(f"SĐT:     {user.phone}")
        print("\n--- THÔNG TIN ĐẶT PHÒNG ---")
        print(f"Phòng:   {room['Room_Num']} ({room['Type_Name']})")
        print(f"Ngày:    {d_in} đến {d_out}")
        print(f"Đơn giá: {int(room['Overnight_price']):,} VND")
        
        deposit = float(room['Overnight_price']) * 0.5
        print(f"\n💰  TIỀN CỌC CẦN THANH TOÁN (50%): {int(deposit):,} VND")
        
        confirm = input("\n👉 Bạn có xác nhận thanh toán? (y/n): ")
        if confirm.lower() == 'y':
            print("\n... Đang tạo mã QR ...")
            time.sleep(1)
            print("╔════════════════════════════╗")
            print("║      QUÉT MÃ QR ĐỂ TT      ║")
            print("║      [  QR CODE  ]         ║")
            print(f"║   PAY: {int(deposit):,} VND      ║")
            print("╚════════════════════════════╝")
            
            input("✅  Nhấn Enter sau khi đã chuyển khoản thành công...")
            
            ok, res = self.book_ctrl.create_booking(user.user_id, room['Room_Num'], d_in, d_out)
            if ok:
                print(f"🎉  {res}")
                print("Đơn hàng đã được lưu vào Lịch sử đặt phòng.")
            else:
                print(f"❌  {res}")
        else:
            print("🚫  Đã hủy giao dịch.")

    def show_user_profile(self):
        user = self.auth_ctrl.current_user
        print("\n" + "="*30)
        print("👤  MY PROFILE")
        print("="*30)
        print(f"ID:    {user.user_id}")
        print(f"Tên:   {user.full_name}")
        print(f"SĐT:   {user.phone}")
        print(f"Email: {user.email}")
        print(f"Vai trò: {user.role}")
        
        print("\n📜  LỊCH SỬ ĐẶT PHÒNG:")
        history = self.book_ctrl.get_user_history(user.user_id)
        if not history:
            print("--> Chưa có đơn đặt phòng nào.")
        else:
            print(f"{'Ngày đặt':<12} | {'Phòng':<6} | {'Check-in':<12} | {'Giá':<12} | {'Trạng thái'}")
            for h in history:
                print(f"{str(h['Booking_Date']):<12} | {h['Room_Num']:<6} | {str(h['Check_in']):<12} | {int(h['price']):,<} | {h['Status_Book']}")
        input("\nNhấn Enter để quay lại...")

    def handle_staff_process(self):
        print("\n--- QUẢN LÝ BOOKING (STAFF) ---")
        print("1. Danh sách Booking  |  2. Check-in  |  3. Check-out")
        c = input("Chọn: ")
        if c == '1':
            bookings = self.book_ctrl.get_all_bookings()
            print(f"{'ID':<15} | {'Khách':<15} | {'Phòng':<6} | {'Status'}")
            for b in bookings:
                print(f"{b['Booking_ID']:<15} | {b['Full_Name']:<15} | {b['Room_Num']:<6} | {b['Status_Book']}")
        elif c == '2':
            print(self.book_ctrl.check_in_guest(input("Nhập ID: "))[1])
        elif c == '3':
            print(self.book_ctrl.check_out_guest(input("Nhập ID: "))[1])

    def handle_admin_users(self):
        users = self.admin_ctrl.get_all_users()
        print(f"\n--- DANH SÁCH {len(users)} NGƯỜI DÙNG ---")
        for u in users:
            print(f"{u['User_ID']} | {u['Full_Name']} | {u['Name_Role']}")
        
        if input("Xóa user? (y/n): ") == 'y':
            print(self.admin_ctrl.delete_user(input("Nhập ID: "))[1])

    def handle_admin_rooms(self):
        print("\n--- QUẢN LÝ PHÒNG ---")
        rooms = self.admin_ctrl.get_all_rooms_admin()
        for r in rooms:
            status_icon = "✅" if r['Status_room'] == 'Active' else "🔧"
            print(f"{r['Room_Num']} | {r['Type_Name']} | {int(r['Overnight_price']):,} | {status_icon} {r['Status_room']}")
        
        print("\n1. Sửa Giá (Theo Loại) | 2. Sửa Trạng Thái (Bảo trì/Hoạt động)")
        c = input("Chọn: ")
        r_num = input("Nhập số phòng (VD: 101): ")
        
        if c == '1':
            price = input("Nhập giá mới: ")
            print(self.admin_ctrl.update_room_price(r_num, price)[1])
        elif c == '2':
            print("1. Active | 2. Maintenance | 3. Inactive")
            st_map = {'1': 'Active', '2': 'Maintenance', '3': 'Inactive'}
            st = st_map.get(input("Chọn trạng thái: "), 'Active')
            print(self.admin_ctrl.update_room_status(r_num, st)[1])

    def handle_admin_stats(self):
        stats = self.admin_ctrl.get_statistics()
        print(f"\n💰 DOANH THU: {int(stats['revenue']):,} VND")
        print(f"📦 TỔNG ĐƠN: {stats['bookings']}")