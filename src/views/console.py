import sys
import os
import datetime

# --- Cấu hình đường dẫn để import được src ---
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from src.controllers.auth_controller import AuthController
from src.controllers.booking_controller import BookingController
from src.controllers.admin_controller import AdminController

class NoizeeConsole:
    def __init__(self):
        self.auth_ctrl = AuthController()
        self.book_ctrl = BookingController()
        self.admin_ctrl = AdminController()

    def clear(self):
        # Lệnh xóa màn hình cho gọn (Windows: cls, Mac/Linux: clear)
        os.system('cls' if os.name == 'nt' else 'clear')

    def print_header(self, title):
        print("\n" + "="*40)
        print(f" {title.upper()}")
        print("="*40)

    # ==========================================
    # MAIN ENTRY
    # ==========================================
    def run(self):
        while True:
            self.print_header("NOIZEE HOTEL SYSTEM (CLI)")
            print("1. Đăng nhập")
            print("2. Đăng ký")
            print("0. Thoát")
            choice = input(">> Chọn: ")

            if choice == '1': self.screen_login()
            elif choice == '2': self.screen_register()
            elif choice == '0': print("Bye!"); break
            else: print("Sai cú pháp!")

    # ==========================================
    # AUTHENTICATION
    # ==========================================
    def screen_register(self):
        self.print_header("ĐĂNG KÝ TÀI KHOẢN")
        name = input("Họ tên: ")
        email = input("Email: ")
        pw = input("Mật khẩu: ")
        phone = input("SĐT (10 số): ")
        
        success, msg = self.auth_ctrl.register(name, email, pw, phone)
        print(f"\n=> {msg}")
        input("Ấn Enter để quay lại...")

    def screen_login(self):
        self.print_header("ĐĂNG NHẬP")
        email = input("Email: ")
        pw = input("Mật khẩu: ")
        
        success, msg = self.auth_ctrl.login(email, pw)
        if success:
            print(f"\n=> {msg}")
            user = self.auth_ctrl.current_user
            if user.role == 'Admin': self.dashboard_admin()
            elif user.role == 'Staff': self.dashboard_staff()
            else: self.dashboard_member()
        else:
            print(f"\n=> LỖI: {msg}")
            input("Ấn Enter để thử lại...")

    # ==========================================
    # 1. MEMBER DASHBOARD
    # ==========================================
    def dashboard_member(self):
        while True:
            u = self.auth_ctrl.current_user
            self.print_header(f"HELLO, {u.full_name}")
            print("1. Tìm & Đặt phòng")
            print("2. Hồ sơ & Lịch sử & Hủy phòng")
            print("3. Đổi thông tin cá nhân")
            print("0. Đăng xuất")
            c = input(">> Chọn: ")
            
            if c == '1': self.member_search_room()
            elif c == '2': self.member_profile()
            elif c == '3': self.member_update_profile()
            elif c == '0': self.auth_ctrl.logout(); break

    def member_search_room(self):
        self.print_header("TÌM PHÒNG")
        print("Định dạng ngày: YYYY-MM-DD (Ví dụ: 2026-01-30)")
        d_in_str = input("Ngày Check-in: ")
        d_out_str = input("Ngày Check-out: ")
        
        try:
            d_in = datetime.datetime.strptime(d_in_str, "%Y-%m-%d").date()
            d_out = datetime.datetime.strptime(d_out_str, "%Y-%m-%d").date()
            
            # Validate Date
            if d_in < datetime.date.today():
                print("\n=> LỖI: Ngày check-in không được ở quá khứ!")
                input(); return
            if d_out <= d_in:
                print("\n=> LỖI: Ngày check-out phải sau ngày check-in!")
                input(); return

            rooms = self.book_ctrl.search_rooms(str(d_in), str(d_out))
            
            if not rooms:
                print("=> Không tìm thấy phòng trống.")
            else:
                print(f"\nTìm thấy {len(rooms)} phòng trống:")
                print(f"{'Phòng':<10} {'Loại':<15} {'Giá (VND)':<15} {'Mô tả'}")
                print("-" * 60)
                for r in rooms:
                    print(f"{r['Room_Num']:<10} {r['Type_Name']:<15} {int(r['Overnight_price']):<15} {r['Description'][:20]}...")
                
                pick = input("\nNhập SỐ PHÒNG để đặt (hoặc Enter để quay lại): ")
                if pick:
                    self.member_process_booking(pick, d_in, d_out)
        except ValueError:
            print("\n=> LỖI: Sai định dạng ngày tháng!")
        input("Ấn Enter để tiếp tục...")

    def member_process_booking(self, room_num, d_in, d_out):
        # Lấy thông tin phòng để tính tiền
        room = self.book_ctrl.get_room_detail(room_num)
        if not room:
            print("=> Số phòng không hợp lệ.")
            return

        days = (d_out - d_in).days
        total = float(room['Overnight_price']) * days
        deposit = total * 0.2 # 20% Cọc

        print("\n" + "*"*30)
        print("XÁC NHẬN ĐẶT PHÒNG")
        print(f"Phòng: {room['Room_Num']} ({room['Type_Name']})")
        print(f"Thời gian: {d_in} -> {d_out} ({days} đêm)")
        print(f"Tổng tiền: {int(total):,} VND")
        print(f"CỌC TRƯỚC (20%): {int(deposit):,} VND")
        print("*"*30)
        
        conf = input("Gõ 'yes' để xác nhận thanh toán: ")
        if conf.lower() == 'yes':
            ok, msg = self.book_ctrl.create_booking(self.auth_ctrl.current_user.user_id, room_num, str(d_in), str(d_out), total)
            print(f"\n=> {msg}")
        else:
            print("\n=> Đã hủy thao tác.")

    def member_profile(self):
        self.print_header("LỊCH SỬ ĐẶT PHÒNG")
        hists = self.book_ctrl.get_user_history(self.auth_ctrl.current_user.user_id)
        
        if not hists: print("Chưa có lịch sử nào."); input(); return

        print(f"{'ID':<10} {'Phòng':<8} {'Check-in':<12} {'Status':<12}")
        print("-" * 50)
        for h in hists:
            print(f"{h['Booking_ID']:<10} {h['Room_Num']:<8} {str(h['Check_in']):<12} {h['Status_Book']}")
        
        print("\n[C] Cancel Booking (Hủy phòng) | [Enter] Quay lại")
        act = input(">> ")
        if act.lower() == 'c':
            bid = input("Nhập ID đơn muốn hủy: ")
            ok, msg = self.book_ctrl.cancel_booking_user(bid)
            print(f"\n=> {msg}")
            input()

    def member_update_profile(self):
        u = self.auth_ctrl.current_user
        self.print_header("CẬP NHẬT HỒ SƠ")
        print(f"Hiện tại: {u.full_name} | {u.phone}")
        
        new_name = input("Tên mới: ")
        new_phone = input("SĐT mới: ")
        new_pass = input("Mật khẩu mới (Enter để bỏ qua): ")
        
        ok, msg = self.auth_ctrl.update_profile(u.user_id, new_name, new_phone, new_pass if new_pass else None)
        print(f"\n=> {msg}")
        input()

    # ==========================================
    # 2. STAFF DASHBOARD
    # ==========================================
    def dashboard_staff(self):
        while True:
            self.print_header("STAFF DASHBOARD")
            print("1. Xem danh sách đặt phòng (Check-in/Out)")
            print("2. Sơ đồ phòng & Walk-in")
            print("0. Đăng xuất")
            c = input(">> Chọn: ")
            if c == '1': self.staff_bookings()
            elif c == '2': self.staff_map_walkin()
            elif c == '0': self.auth_ctrl.logout(); break

    def staff_bookings(self):
        bs = self.book_ctrl.get_all_bookings_for_staff()
        print(f"\n{'ID':<10} {'Khách':<15} {'Phòng':<6} {'Trạng thái':<12} {'Hành động'}")
        print("-" * 70)
        for b in bs:
            act = ""
            if b['Status_Book'] == 'Confirmed': act = "[CI] Check-in"
            elif b['Status_Book'] == 'Checked_in': act = "[CO] Check-out"
            print(f"{b['Booking_ID']:<10} {b['Full_Name']:<15} {b['Room_Num']:<6} {b['Status_Book']:<12} {act}")
        
        cmd = input("\nNhập Lệnh (CI <ID> hoặc CO <ID>) hoặc Enter về: ").split()
        if len(cmd) == 2:
            action, bid = cmd[0].upper(), cmd[1]
            if action == 'CI': self.book_ctrl.check_in_guest(bid); print("=> Done Check-in")
            elif action == 'CO': self.book_ctrl.check_out_guest(bid); print("=> Done Check-out")
            input()

    def staff_map_walkin(self):
        rooms = self.book_ctrl.get_room_status_map()
        print("\n--- TRẠNG THÁI PHÒNG ---")
        for r in rooms:
            status = r['Current_Status']
            print(f"P.{r['Room_Num']} [{status}] - {int(r['Overnight_Price']):,} VND")
        
        pick = input("\nNhập số phòng TRỐNG (Available) để Walk-in (hoặc Enter về): ")
        
        # Tìm phòng xem có đúng Available không
        selected = next((r for r in rooms if r['Room_Num'] == pick and r['Current_Status'] == 'Available'), None)
        
        if selected:
            print(f"\n--- WALK-IN P.{pick} ---")
            c_name = input("Tên khách: ")
            c_phone = input("SĐT: ")
            try:
                d_in = datetime.date.today()
                days = int(input("Ở bao nhiêu đêm?: "))
                if days < 1: days = 1
                d_out = d_in + datetime.timedelta(days=days)
                total = float(selected['Overnight_Price']) * days
                
                print(f"=> Tổng tiền: {int(total):,} VND")
                confirm = input("Gõ 'ok' để xác nhận: ")
                if confirm == 'ok':
                    ok, msg = self.book_ctrl.process_walkin(c_name, c_phone, pick, str(d_in), str(d_out), total)
                    print(f"=> {msg}")
            except ValueError:
                print("=> Nhập số đêm không hợp lệ.")
            input()

    # ==========================================
    # 3. ADMIN DASHBOARD
    # ==========================================
    def dashboard_admin(self):
        while True:
            self.print_header("ADMIN DASHBOARD")
            stats = self.admin_ctrl.get_statistics()
            print(f"Doanh thu: {int(stats['revenue']):,} VND | Đơn: {stats['bookings']} | Users: {stats['members']}")
            print("-" * 30)
            print("1. Quản lý phòng (Sửa giá/Trạng thái)")
            print("2. Quản lý người dùng")
            print("3. Xem tất cả Booking")
            print("0. Đăng xuất")
            c = input(">> Chọn: ")
            
            if c == '1': self.admin_rooms()
            elif c == '2': self.admin_users()
            elif c == '3': self.admin_all_bookings()
            elif c == '0': self.auth_ctrl.logout(); break

    def admin_rooms(self):
        rooms = self.admin_ctrl.get_all_rooms_admin()
        print(f"\n{'Phòng':<6} {'Giá':<10} {'Trạng thái'}")
        for r in rooms:
            print(f"{r['Room_Num']:<6} {int(r['Overnight_Price']):<10} {r['Status_Room']}")
        
        pick = input("\nNhập số phòng muốn sửa (Enter để thoát): ")
        if pick:
            new_price = input("Giá mới (>0): ")
            new_status = input("Trạng thái (Active/Maintenance): ")
            try:
                p_val = float(new_price)
                if p_val <= 0: raise ValueError
                self.admin_ctrl.update_room_price(pick, p_val)
                self.admin_ctrl.update_room_status(pick, new_status)
                print("=> Cập nhật thành công!")
            except:
                print("=> Lỗi: Giá phải là số > 0")
            input()

    def admin_users(self):
        users = self.admin_ctrl.get_all_users()
        print(f"\n{'ID':<6} {'Tên':<15} {'Role':<8} {'Action'}")
        for u in users:
            print(f"{u['User_ID']:<6} {u['Full_Name']:<15} {u['Name_Role']:<8}")
        
        uid = input("\nNhập ID User muốn XÓA (Enter thoát): ")
        if uid:
            if self.admin_ctrl.delete_user(uid): print("=> Đã xóa!")
            else: print("=> Không thể xóa Admin hoặc User không tồn tại.")
            input()

    def admin_all_bookings(self):
        bs = self.admin_ctrl.get_all_bookings_admin()
        for b in bs:
            print(f"{b['Booking_ID']} | {b['Full_Name']} | {b['Room_Num']} | {b['Status_Book']}")
        input("\nEnter để quay lại...")

