# src/controllers/booking_controller.py
from src.database import Database
import datetime

class BookingController:
    def __init__(self):
        self.db = Database()

    # --- UC02 & UC03: Tìm kiếm phòng ---
    def search_rooms(self, check_in=None, check_out=None):
        # Query cơ bản lấy thông tin phòng và giá
        sql = """
            SELECT r.Room_ID, r.Room_Num, t.Type_Name, t.Overnight_price, t.maxGuests 
            FROM Room r 
            JOIN RoomTypes t ON r.Type_ID = t.Type_ID 
            WHERE r.Status_room = 'Active'
        """
        
        # Nếu không nhập ngày -> Trả về tất cả phòng đang Active
        if not check_in or not check_out:
            return self.db.fetch_all(sql)

        # UC07: Check Availability (Lọc trùng lịch)
        # Loại bỏ các phòng đã có Booking "Confirmed" hoặc "Checked_in" trong khoảng thời gian đó
        sql_avail = sql + """
            AND r.Room_ID NOT IN (
                SELECT Room_ID FROM Booking 
                WHERE Status_Book IN ('Confirmed', 'Checked_in')
                AND (Check_in < %s AND Check_out > %s)
            )
        """
        # Logic: (StartA < EndB) and (EndA > StartB) là công thức check trùng lặp thời gian chuẩn
        return self.db.fetch_all(sql_avail, (check_out, check_in))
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