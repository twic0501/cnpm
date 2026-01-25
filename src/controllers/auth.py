from src.database import Database
from src.models.user import User
import datetime
import random

class AuthController:
    def __init__(self):
        self.db = Database()
        self.current_user = None

    def login(self, email, password):
        # UC05
        sql = "SELECT * FROM User WHERE Email = %s AND Pass = %s"
        data = self.db.fetch_one(sql, (email, password))
        if data:
            self.current_user = User(
                user_id=data['User_ID'],
                full_name=data['Full_Name'],
                email=data['Email'],
                role=data['Name_Role'],
                phone=data['Phone']
            )
            return True, "Đăng nhập thành công!"
        return False, "Sai email hoặc mật khẩu."

    def register(self, fullname, email, password, phone):
        # UC01
        if self.db.fetch_one("SELECT * FROM User WHERE Email = %s", (email,)):
            return False, "Email đã tồn tại."
        
        # Sửa lại ID dài cho an toàn
        uid = f"U{int(datetime.datetime.now().timestamp())}"
        
        sql = "INSERT INTO User (User_ID, Full_Name, Email, Pass, Phone, Name_Role) VALUES (%s, %s, %s, %s, %s, 'Member')"
        if self.db.execute(sql, (uid, fullname, email, password, phone)):
            return True, "Đăng ký thành công!"
        return False, "Lỗi hệ thống."

    # --- UC06: Quên mật khẩu ---
    def check_email_exist(self, email):
        user = self.db.fetch_one("SELECT * FROM User WHERE Email = %s", (email,))
        return user is not None

    def update_password(self, email, new_pass):
        if self.db.execute("UPDATE User SET Pass = %s WHERE Email = %s", (new_pass, email)):
            return True, "Đổi mật khẩu thành công! Hãy đăng nhập lại."
        return False, "Lỗi hệ thống."

    # --- HÀM MỚI THÊM ĐỂ SỬA LỖI ---
    def logout(self):
        self.current_user = None