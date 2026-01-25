# src/controllers/admin_controller.py
from src.database import Database

class AdminController:
    def __init__(self):
        self.db = Database()

    # --- UC18: Quản lý người dùng ---
    def get_all_users(self):
        # Lấy danh sách user (trừ password)
        sql = "SELECT User_ID, Full_Name, Email, Phone, Name_Role FROM User"
        return self.db.fetch_all(sql)

    def delete_user(self, user_id):
        # Không cho xóa chính Admin (giả sử Admin ID là U001 hoặc check role)
        user = self.db.fetch_one("SELECT Name_Role FROM User WHERE User_ID = %s", (user_id,))
        if user and user['Name_Role'] == 'Admin':
            return False, "Không thể xóa tài khoản Admin!"
            
        if self.db.execute("DELETE FROM User WHERE User_ID = %s", (user_id,)):
            return True, "Xóa người dùng thành công."
        return False, "Không tìm thấy User ID."

    # --- UC19: Báo cáo thống kê ---
    def get_statistics(self):
        # 1. Tổng doanh thu (Tính tổng giá các đơn đã đặt)
        # Chỉ tính các đơn Confirmed, Checked_in, Completed
        sql_revenue = """
            SELECT SUM(price) as TotalRevenue 
            FROM Booking 
            WHERE Status_Book IN ('Confirmed', 'Checked_in', 'Completed')
        """
        res_revenue = self.db.fetch_one(sql_revenue)
        total_revenue = res_revenue['TotalRevenue'] if res_revenue['TotalRevenue'] else 0

        # 2. Tổng số đơn đặt
        sql_count = "SELECT COUNT(*) as TotalBookings FROM Booking"
        res_count = self.db.fetch_one(sql_count)
        
        # 3. Thống kê theo trạng thái
        sql_status = "SELECT Status_Book, COUNT(*) as Cnt FROM Booking GROUP BY Status_Book"
        status_stats = self.db.fetch_all(sql_status)

        return {
            "revenue": total_revenue,
            "bookings": res_count['TotalBookings'],
            "by_status": status_stats
        }
    def get_all_rooms_admin(self):
        # Lấy tất cả phòng kể cả Maintenance
        sql = """
            SELECT r.Room_ID, r.Room_Num, r.Status_room, t.Type_Name, t.Overnight_price 
            FROM Room r JOIN RoomTypes t ON r.Type_ID = t.Type_ID
            ORDER BY r.Room_Num ASC
        """
        return self.db.fetch_all(sql)

    def update_room_status(self, room_num, new_status):
        # Update trạng thái (Active/Maintenance)
        sql = "UPDATE Room SET Status_room = %s WHERE Room_Num = %s"
        if self.db.execute(sql, (new_status, room_num)):
            return True, f"Cập nhật phòng {room_num} thành {new_status}"
        return False, "Lỗi update hoặc không tìm thấy phòng."

    def update_room_price(self, room_num, new_price):
        # Lưu ý: Giá nằm ở bảng RoomTypes. Sửa giá 1 phòng sẽ ảnh hưởng các phòng cùng loại.
        # Logic: Tìm Type_ID của phòng đó rồi update bảng RoomTypes
        room = self.db.fetch_one("SELECT Type_ID FROM Room WHERE Room_Num = %s", (room_num,))
        if not room: return False, "Không tìm thấy phòng."
        
        type_id = room['Type_ID']
        sql = "UPDATE RoomTypes SET Overnight_price = %s WHERE Type_ID = %s"
        if self.db.execute(sql, (new_price, type_id)):
            return True, "Cập nhật giá thành công (Áp dụng cho toàn bộ loại phòng này)."
        return False, "Lỗi update."