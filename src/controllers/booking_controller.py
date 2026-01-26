from src.database import Database
import datetime
import random

class BookingController:
    def __init__(self):
        self.db = Database()

    def generate_booking_id(self):
        while True:
            today_str = datetime.datetime.now().strftime("%y%m%d")
            rand_num = random.randint(100, 999)
            bid = f"B{today_str}{rand_num}" 
            if not self.db.fetch_one("SELECT Booking_ID FROM Booking WHERE Booking_ID = %s", (bid,)): return bid

    def search_rooms(self, check_in=None, check_out=None, room_class="All Classes"):
        sql = """
            SELECT r.Room_ID, r.Room_Num, t.Type_Name, t.Overnight_Price as Overnight_price, 
                   t.MaxGuests as maxGuests, t.Description, t.Amenities
            FROM Room r JOIN Room_Types t ON r.Type_ID = t.Type_ID 
            WHERE r.Status_Room = 'Active'
        """
        params = []
        if room_class and room_class != "All Classes":
            keyword = ""
            if "Standard" in room_class: keyword = "Std"
            elif "Deluxe" in room_class: keyword = "Dlx"
            elif "Suite" in room_class: keyword = "Suite"
            if keyword:
                sql += " AND t.Type_Name LIKE %s"
                params.append(f"%{keyword}%")
        
        if check_in and check_out:
            # [LOGIC QUAN TRỌNG]: Chỉ lọc những phòng Confirmed hoặc Checked_in.
            # Phòng Cancelled hoặc Completed (đã check-out xong) sẽ được coi là trống cho đợt mới.
            sql += """
                AND r.Room_ID NOT IN (
                    SELECT Room_ID FROM Booking 
                    WHERE Status_Book IN ('Confirmed', 'Checked_in')
                    AND (Check_in < %s AND Check_out > %s)
                )
            """
            params.append(check_out); params.append(check_in)
        
        sql += " ORDER BY r.Room_Num ASC"
        return self.db.fetch_all(sql, tuple(params))

    def get_room_detail(self, room_num):
        sql = """
            SELECT r.Room_ID, r.Room_Num, r.Status_Room as Status_room,
                   t.Type_Name, t.Overnight_Price as Overnight_price, 
                   t.MaxGuests as maxGuests, t.Description, t.Amenities
            FROM Room r JOIN Room_Types t ON r.Type_ID = t.Type_ID WHERE r.Room_Num = %s
        """
        return self.db.fetch_one(sql, (room_num,))

    def create_booking(self, user_id, room_num, check_in, check_out, total_price):
        room = self.db.fetch_one("SELECT Room_ID FROM Room WHERE Room_Num = %s", (room_num,))
        if not room: return False, "Lỗi phòng"
        
        is_taken = self.db.fetch_one("""
            SELECT * FROM Booking WHERE Room_ID = %s 
            AND Status_Book IN ('Confirmed', 'Checked_in')
            AND (Check_in < %s AND Check_out > %s)
        """, (room['Room_ID'], check_out, check_in))
        if is_taken: return False, "Phòng vừa bị người khác đặt!"

        b_id = self.generate_booking_id()
        sql = "INSERT INTO Booking (Booking_ID, User_ID, Room_ID, Check_in, Check_out, Price, Status_Book, Booking_Date) VALUES (%s, %s, %s, %s, %s, %s, 'Confirmed', CURDATE())"
        if self.db.execute(sql, (b_id, user_id, room['Room_ID'], check_in, check_out, total_price)): return True, b_id
        return False, "Lỗi Database"

    def get_user_history(self, user_id):
        sql = """SELECT b.Booking_ID, r.Room_Num, b.Check_in, b.Check_out, b.Price as price, b.Status_Book 
                 FROM Booking b JOIN Room r ON b.Room_ID = r.Room_ID 
                 WHERE b.User_ID = %s ORDER BY b.Booking_Date DESC"""
        return self.db.fetch_all(sql, (user_id,))

    # [MỚI] Hủy phòng
    def cancel_booking_user(self, booking_id):
        # 1. Kiểm tra trạng thái
        booking = self.db.fetch_one("SELECT Status_Book FROM Booking WHERE Booking_ID = %s", (booking_id,))
        if not booking: return False, "Không tìm thấy đơn."
        
        st = booking['Status_Book']
        if st == 'Completed': return False, "Đơn đã hoàn tất, không thể hủy."
        if st == 'Checked_in': return False, "Đang ở trong phòng, vui lòng liên hệ lễ tân."
        if st == 'Cancelled': return False, "Đơn này đã hủy rồi."

        # 2. Cập nhật thành Cancelled
        if self.db.execute("UPDATE Booking SET Status_Book = 'Cancelled' WHERE Booking_ID = %s", (booking_id,)):
            return True, "Hủy thành công. Lưu ý: Tiền cọc không được hoàn lại."
        return False, "Lỗi hệ thống."

    # --- STAFF & WALKIN ---
    def get_all_bookings_for_staff(self):
        return self.db.fetch_all("SELECT b.Booking_ID, u.Full_Name, r.Room_Num, b.Check_in, b.Check_out, b.Status_Book, b.Price FROM Booking b JOIN User u ON b.User_ID = u.User_ID JOIN Room r ON b.Room_ID = r.Room_ID ORDER BY b.Check_in DESC")

    def check_in_guest(self, bid): return self.db.execute("UPDATE Booking SET Status_Book='Checked_in' WHERE Booking_ID=%s", (bid,))
    def check_out_guest(self, bid): return self.db.execute("UPDATE Booking SET Status_Book='Completed' WHERE Booking_ID=%s", (bid,))

    def get_room_status_map(self):
        today = str(datetime.date.today())
        rooms = self.db.fetch_all("SELECT r.Room_Num, r.Status_Room, t.Overnight_Price, t.Type_Name FROM Room r JOIN Room_Types t ON r.Type_ID=t.Type_ID ORDER BY r.Room_Num")
        busy = {b['Room_Num'] for b in self.db.fetch_all("SELECT r.Room_Num FROM Booking b JOIN Room r ON b.Room_ID=r.Room_ID WHERE b.Status_Book IN ('Confirmed','Checked_in') AND (b.Check_in<=%s AND b.Check_out>%s)", (today,today))}
        
        for r in rooms: 
            if r['Status_Room'] != 'Active': r['Current_Status'] = 'Maintenance'
            elif r['Room_Num'] in busy: r['Current_Status'] = 'Occupied'
            else: r['Current_Status'] = 'Available'
        return rooms

    def process_walkin(self, name, phone, room_num, check_in, check_out, total_price):
        user = self.db.fetch_one("SELECT User_ID FROM User WHERE Phone=%s", (phone,))
        if user: uid = user['User_ID']
        else:
            while True: 
                uid = f"W{random.randint(100,999)}"
                if not self.db.fetch_one("SELECT User_ID FROM User WHERE User_ID=%s", (uid,)): break
            self.db.execute("INSERT INTO User (User_ID, Full_Name, Email, Pass, Phone, Name_Role) VALUES (%s, %s, %s, '123', %s, 'Member')", (uid, name, f"{phone}@walkin", phone))
        
        room = self.db.fetch_one("SELECT Room_ID FROM Room WHERE Room_Num=%s", (room_num,))
        if not room: return False, "Lỗi phòng"
        
        bid = self.generate_booking_id()
        if self.db.execute("INSERT INTO Booking (Booking_ID, User_ID, Room_ID, Check_in, Check_out, Price, Status_Book, Booking_Date) VALUES (%s, %s, %s, %s, %s, %s, 'Checked_in', CURDATE())", (bid, uid, room['Room_ID'], check_in, check_out, total_price)):
            return True, f"Check-in thành công! Tổng: {int(total_price):,} VND"
        return False, "Lỗi Database"