# src/controllers/booking_controller.py
from src.database import Database
import datetime

class BookingController:
    def __init__(self):
        self.db = Database()

    # --- UC02 & UC03: Tìm kiếm phòng ---
    def search_rooms(self, check_in=None, check_out=None, room_class="All Classes"):
        # 1. Query cơ bản
        sql = """
            SELECT r.Room_ID, r.Room_Num, t.Type_Name, t.Overnight_price, t.maxGuests, t.Description, t.Amenities
            FROM Room r 
            JOIN RoomTypes t ON r.Type_ID = t.Type_ID 
            WHERE r.Status_room = 'Active'
        """
        params = []

        # 2. Lọc theo Loại phòng (NẾU CÓ)
        if room_class and room_class != "All Classes":
            # So sánh chuỗi gần đúng (VD: "Standard" nằm trong "Standard Double")
            sql += " AND t.Type_Name LIKE %s"
            params.append(f"%{room_class}%")

        # 3. Lọc theo Ngày (Logic cũ)
        if check_in and check_out:
            # Query loại bỏ phòng đã đặt
            sql += """
                AND r.Room_ID NOT IN (
                    SELECT Room_ID FROM Booking 
                    WHERE Status_Book IN ('Confirmed', 'Checked_in')
                    AND (Check_in < %s AND Check_out > %s)
                )
            """
            params.append(check_out)
            params.append(check_in)
        
        # Sắp xếp theo số phòng
        sql += " ORDER BY r.Room_Num ASC"

        return self.db.fetch_all(sql, tuple(params))
    def get_room_detail(self, room_num):
        sql = """
            SELECT r.Room_ID, r.Room_Num, r.Status_room,
                   t.Type_Name, t.Overnight_price, t.maxGuests, t.Description, t.Amenities
            FROM Room r 
            JOIN RoomTypes t ON r.Type_ID = t.Type_ID 
            WHERE r.Room_Num = %s
        """
        return self.db.fetch_one(sql, (room_num,))

    # --- [MỚI] LẤY LỊCH SỬ ĐẶT PHÒNG ---
    def get_user_history(self, user_id):
        sql = """
            SELECT b.Booking_ID, r.Room_Num, b.Check_in, b.Check_out, b.price, b.Status_Book, b.Booking_Date
            FROM Booking b
            JOIN Room r ON b.Room_ID = r.Room_ID
            WHERE b.User_ID = %s
            ORDER BY b.Booking_Date DESC
        """
        return self.db.fetch_all(sql, (user_id,))
    # --- UC08: Đặt phòng ---
    def create_booking(self, user_id, room_num, check_in, check_out):
        # 1. Lấy thông tin phòng từ số phòng (Room_Num)
        room = self.db.fetch_one("""
            SELECT r.Room_ID, t.Overnight_price 
            FROM Room r JOIN RoomTypes t ON r.Type_ID = t.Type_ID 
            WHERE r.Room_Num = %s
        """, (room_num,))
        
        if not room:
            return False, "Số phòng không tồn tại!"

        # 2. Check trùng lần cuối (Double Check)
        is_taken = self.db.fetch_one("""
            SELECT * FROM Booking WHERE Room_ID = %s 
            AND Status_Book IN ('Confirmed', 'Checked_in')
            AND (Check_in < %s AND Check_out > %s)
        """, (room['Room_ID'], check_out, check_in))
        
        if is_taken:
            return False, "Phòng này vừa có người đặt xong!"

        # 3. Tạo Booking ID (Dùng timestamp cho đơn giản và không trùng)
        b_id = f"B{int(datetime.datetime.now().timestamp())}"
        
        # 4. Insert Booking
        sql_insert = """
            INSERT INTO Booking (Booking_ID, User_ID, Room_ID, Check_in, Check_out, price, Status_Book, Booking_Date)
            VALUES (%s, %s, %s, %s, %s, %s, 'Confirmed', CURDATE())
        """
        if self.db.execute(sql_insert, (b_id, user_id, room['Room_ID'], check_in, check_out, room['Overnight_price'])):
            return True, f"Đặt phòng thành công! Mã đơn: {b_id}"
        return False, "Lỗi Database không lưu được."

    # --- UC15: Xem danh sách Booking (Cho Staff) ---
    def get_all_bookings(self):
        sql = """
            SELECT b.Booking_ID, u.Full_Name, r.Room_Num, b.Check_in, b.Check_out, b.Status_Book
            FROM Booking b
            JOIN User u ON b.User_ID = u.User_ID
            JOIN Room r ON b.Room_ID = r.Room_ID
            ORDER BY b.Booking_Date DESC
        """
        return self.db.fetch_all(sql)

    # --- UC16: Check-in khách (Cho Staff) ---
    def check_in_guest(self, booking_id):
        # BƯỚC 1: Lấy thông tin đơn hàng lên để kiểm tra trước
        check_sql = "SELECT Status_Book FROM Booking WHERE Booking_ID = %s"
        booking = self.db.fetch_one(check_sql, (booking_id,))
        
        # 1.1 Kiểm tra tồn tại
        if not booking:
            return False, "❌ Lỗi: Mã đặt phòng không tồn tại!"
            
        current_status = booking['Status_Book']

        # 1.2 Kiểm tra logic nghiệp vụ (Validation)
        if current_status == 'Completed':
            return False, "⚠️ Lỗi: Đơn này đã hoàn thành (Khách đã trả phòng rồi)!"
        
        if current_status == 'Checked_in':
            return False, "⚠️ Lỗi: Khách đang ở trong phòng rồi (Đã Check-in trước đó)."
            
        if current_status == 'Cancelled':
            return False, "⚠️ Lỗi: Đơn này đã bị hủy."

        # Chỉ cho phép Check-in nếu trạng thái là 'Confirmed' (hoặc 'New' tùy quy trình)
        if current_status != 'Confirmed':
            return False, f"⚠️ Lỗi: Trạng thái '{current_status}' không thể Check-in."

        # BƯỚC 2: Nếu mọi thứ OK, mới tiến hành Update
        update_sql = "UPDATE Booking SET Status_Book = 'Checked_in' WHERE Booking_ID = %s"
        if self.db.execute(update_sql, (booking_id,)):
            return True, "✅ Check-in thành công! Chúc quý khách vui vẻ."
        
        return False, "❌ Lỗi hệ thống khi cập nhật Database."
    # --- UC17: Check-out khách (Staff) ---
    def check_out_guest(self, booking_id):
        # Logic: Chỉ được Check-out khi trạng thái đang là 'Checked_in'
        # Sau khi check-out, trạng thái chuyển thành 'Completed'
        
        # 1. Kiểm tra tồn tại và trạng thái
        booking = self.db.fetch_one(
            "SELECT * FROM Booking WHERE Booking_ID = %s AND Status_Book = 'Checked_in'", 
            (booking_id,)
        )
        
        if not booking:
            return False, "Lỗi: Đơn này chưa Check-in hoặc mã không tồn tại!"

        # 2. Cập nhật trạng thái
        sql = "UPDATE Booking SET Status_Book = 'Completed' WHERE Booking_ID = %s"
        if self.db.execute(sql, (booking_id,)):
            return True, f"Check-out thành công cho đơn {booking_id}. Hẹn gặp lại quý khách!"
        
        return False, "Lỗi hệ thống khi cập nhật trạng thái."
    def get_all_bookings_for_staff(self):
        """Lấy toàn bộ booking để nhân viên quản lý"""
        sql = """
            SELECT b.Booking_ID, u.Full_Name, r.Room_Num, 
                   b.Check_in, b.Check_out, b.Status_Book, b.price
            FROM Booking b
            JOIN User u ON b.User_ID = u.User_ID
            JOIN Room r ON b.Room_ID = r.Room_ID
            ORDER BY 
                CASE 
                    WHEN b.Status_Book = 'Confirmed' THEN 1
                    WHEN b.Status_Book = 'Checked_in' THEN 2
                    ELSE 3 
                END ASC, 
                b.Check_in DESC
        """
        return self.db.fetch_all(sql)

    # Đảm bảo bạn đã có hàm check_in và check_out (nếu chưa thì thêm vào)
    def get_room_status_map(self):
        """
        Lấy danh sách tất cả phòng và kiểm tra xem hiện tại (Hôm nay) 
        phòng đó có đang bị book (Confirmed/Checked_in) hay không.
        """
        today = str(datetime.date.today())
        
        # Lấy tất cả phòng
        sql_rooms = """
            SELECT r.Room_Num, r.Status_room, t.Type_Name, t.Overnight_price
            FROM Room r
            JOIN RoomTypes t ON r.Type_ID = t.Type_ID
            ORDER BY r.Room_Num ASC
        """
        rooms = self.db.fetch_all(sql_rooms)
        
        # Lấy các phòng đang bận hôm nay
        sql_busy = """
            SELECT Room_ID FROM Booking 
            WHERE Status_Book IN ('Confirmed', 'Checked_in')
            AND (Check_in <= %s AND Check_out > %s)
        """
        busy_data = self.db.fetch_all(sql_busy, (today, today))
        
        # Tạo set chứa ID phòng bận để tra cứu cho nhanh (cần query lấy Room_Num từ Room_ID nếu DB lưu ID)
        # Tuy nhiên để đơn giản, ta query lại Booking join Room để lấy Room_Num
        sql_busy_num = """
            SELECT r.Room_Num FROM Booking b
            JOIN Room r ON b.Room_ID = r.Room_ID
            WHERE b.Status_Book IN ('Confirmed', 'Checked_in')
            AND (b.Check_in <= %s AND b.Check_out > %s)
        """
        busy_res = self.db.fetch_all(sql_busy_num, (today, today))
        busy_rooms = {b['Room_Num'] for b in busy_res}

        # Gắn trạng thái 'Occupied' nếu phòng đang bận
        final_list = []
        for r in rooms:
            status = 'Available' # Mặc định
            if r['Status_room'] != 'Active':
                status = 'Maintenance'
            elif r['Room_Num'] in busy_rooms:
                status = 'Occupied'
            
            r['Current_Status'] = status
            final_list.append(r)
            
        return final_list
    def process_walkin(self, guest_name, phone, room_num, deposit):
        """
        Quy trình:
        1. Kiểm tra SĐT xem User đã có chưa. Nếu chưa -> Tạo User mới tự động.
        2. Tạo Booking với trạng thái 'Checked_in' ngay lập tức.
        """
        # 1. Xử lý User
        user = self.db.fetch_one("SELECT User_ID FROM User WHERE Phone = %s", (phone,))
        if user:
            user_id = user['User_ID']
        else:
            # Tạo User vãng lai mới
            user_id = f"W{int(datetime.datetime.now().timestamp())}"
            # Email giả lập: phone@walkin.com
            fake_email = f"{phone}@walkin.noizee.com"
            sql_user = "INSERT INTO User (User_ID, Full_Name, Email, Pass, Phone, Name_Role) VALUES (%s, %s, %s, '123', %s, 'Member')"
            if not self.db.execute(sql_user, (user_id, guest_name, fake_email, phone)):
                return False, "Lỗi tạo hồ sơ khách hàng."

        # 2. Tạo Booking
        # Mặc định Walk-in là ở 1 đêm (có thể mở rộng chọn ngày sau)
        d_in = str(datetime.date.today())
        d_out = str(datetime.date.today() + datetime.timedelta(days=1))
        
        # Lấy ID phòng
        room = self.db.fetch_one("SELECT Room_ID FROM Room WHERE Room_Num = %s", (room_num,))
        if not room: return False, "Phòng không tồn tại."

        b_id = f"WK{int(datetime.datetime.now().timestamp())}"
        sql_book = """
            INSERT INTO Booking (Booking_ID, User_ID, Room_ID, Check_in, Check_out, price, Status_Book, Booking_Date) 
            VALUES (%s, %s, %s, %s, %s, %s, 'Checked_in', CURDATE())
        """
        # Lưu ý: price ở đây lưu deposit hoặc full price tùy logic, tạm lưu deposit user nhập
        if self.db.execute(sql_book, (b_id, user_id, room['Room_ID'], d_in, d_out, deposit)):
            return True, "Check-in thành công!"
        
        return False, "Lỗi tạo Booking."
    def check_in_guest(self, booking_id):
        return self.db.execute("UPDATE Booking SET Status_Book = 'Checked_in' WHERE Booking_ID = %s", (booking_id,))

    def check_out_guest(self, booking_id):
        return self.db.execute("UPDATE Booking SET Status_Book = 'Completed' WHERE Booking_ID = %s", (booking_id,))