from src.database import Database

class AdminController:
    def __init__(self): self.db = Database()

    def get_statistics(self):
        rev = self.db.fetch_one("SELECT SUM(Price) as T FROM Booking WHERE Status_Book IN ('Confirmed','Checked_in','Completed')")['T'] or 0
        cnt = self.db.fetch_one("SELECT COUNT(*) as C FROM Booking")['C'] or 0
        users = self.db.fetch_one("SELECT COUNT(*) as U FROM User")['U'] or 0
        return {"revenue": rev, "bookings": cnt, "members": users}

    def get_all_rooms_admin(self):
        return self.db.fetch_all("""
            SELECT r.Room_Num, t.Type_Name, t.Overnight_Price, r.Status_Room 
            FROM Room r JOIN Room_Types t ON r.Type_ID=t.Type_ID 
            ORDER BY r.Room_Num
        """)

    def update_room_price(self, n, p):
        # [MỚI] Validate giá trị
        if p <= 0: return False # Giá phải lớn hơn 0
        
        rid = self.db.fetch_one("SELECT Type_ID FROM Room WHERE Room_Num=%s",(n,))
        if not rid: return False
        return self.db.execute("UPDATE Room_Types SET Overnight_Price=%s WHERE Type_ID=%s", (p, rid['Type_ID']))

    def update_room_status(self, n, s):
        return self.db.execute("UPDATE Room SET Status_Room=%s WHERE Room_Num=%s", (s, n))

    def get_all_users(self):
        return self.db.fetch_all("SELECT * FROM User ORDER BY Name_Role ASC")

    def delete_user(self, uid):
        u = self.db.fetch_one("SELECT Name_Role FROM User WHERE User_ID=%s", (uid,))
        if u and u['Name_Role']=='Admin': return False
        return self.db.execute("DELETE FROM User WHERE User_ID=%s", (uid,))

    def get_all_bookings_admin(self):
        return self.db.fetch_all("SELECT b.Booking_ID, u.Full_Name, r.Room_Num, b.Check_in, b.Check_out, b.Price, b.Status_Book FROM Booking b JOIN User u ON b.User_ID=u.User_ID JOIN Room r ON b.Room_ID=r.Room_ID ORDER BY b.Booking_Date DESC")