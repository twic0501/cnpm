# src/controllers/admin_controller.py
from src.database import Database

class AdminController:
    def __init__(self):
        self.db = Database()

    def get_all_users(self):
        return self.db.fetch_all("SELECT User_ID, Full_Name, Email, Phone, Name_Role FROM User")

    def delete_user(self, user_id):
        user = self.db.fetch_one("SELECT Name_Role FROM User WHERE User_ID = %s", (user_id,))
        if user and user['Name_Role'] == 'Admin': return False, "Không thể xóa Admin!"
        if self.db.execute("DELETE FROM User WHERE User_ID = %s", (user_id,)): return True, "Đã xóa người dùng."
        return False, "Lỗi khi xóa."

    def get_all_rooms_admin(self):
        # Lấy tất cả phòng để Admin sửa
        sql = """
            SELECT r.Room_ID, r.Room_Num, r.Status_room, t.Type_Name, t.Overnight_price 
            FROM Room r JOIN RoomTypes t ON r.Type_ID = t.Type_ID
            ORDER BY r.Room_Num ASC
        """
        return self.db.fetch_all(sql)

    def update_room_price(self, room_num, new_price):
        # Sửa giá theo loại phòng của phòng đó
        room = self.db.fetch_one("SELECT Type_ID FROM Room WHERE Room_Num = %s", (room_num,))
        if not room: return False, "Lỗi tìm phòng."
        if self.db.execute("UPDATE RoomTypes SET Overnight_price = %s WHERE Type_ID = %s", (new_price, room['Type_ID'])):
            return True, "Đã cập nhật giá mới!"
        return False, "Lỗi cập nhật."

    def update_room_status(self, room_num, new_status):
        if self.db.execute("UPDATE Room SET Status_room = %s WHERE Room_Num = %s", (new_status, room_num)):
            return True, f"Trạng thái phòng {room_num} đã đổi thành {new_status}"
        return False, "Lỗi cập nhật."

    def get_statistics(self):
        rev = self.db.fetch_one("SELECT SUM(price) as T FROM Booking WHERE Status_Book IN ('Confirmed','Checked_in','Completed')")['T'] or 0
        cnt = self.db.fetch_one("SELECT COUNT(*) as C FROM Booking")['C'] or 0
        return {"revenue": rev, "bookings": cnt}