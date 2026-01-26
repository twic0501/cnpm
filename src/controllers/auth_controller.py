from src.database import Database
import random
import re 

class AuthController:
    def __init__(self):
        self.db = Database()
        self.current_user = None

    def login(self, email, password):
        if not email or not password:
            return False, "Vui lòng nhập Email và Mật khẩu."
            
        sql = "SELECT * FROM User WHERE Email = %s AND Pass = %s"
        user = self.db.fetch_one(sql, (email, password))
        
        if user:
            class UserObj:
                def __init__(self, data):
                    self.user_id = data['User_ID']
                    self.full_name = data['Full_Name']
                    self.email = data['Email']
                    self.phone = data['Phone']
                    self.role = data['Name_Role']
            self.current_user = UserObj(user)
            return True, "Đăng nhập thành công!"
        return False, "Sai Email hoặc Mật khẩu."

    def register(self, name, email, password, phone):
        # 1. Xử lý khoảng trắng
        name = name.strip()
        email = email.strip()
        password = password.strip()
        phone = phone.strip()

        # 2. Kiểm tra để trống
        if not name: return False, "Lỗi: Thiếu 'Họ tên'."
        if not email: return False, "Lỗi: Thiếu 'Email'."
        if not password: return False, "Lỗi: Thiếu 'Mật khẩu'."
        if not phone: return False, "Lỗi: Thiếu 'Số điện thoại'."

        # 3. Validate Email (CHUẨN QUỐC TẾ)
        # Regex này yêu cầu: [Tên] @ [Tên Miền] . [Đuôi từ 2 ký tự trở lên]
        # Ví dụ đúng: abc@xyz.com, contact@fpt.edu.vn
        # Ví dụ sai: abc@xyz (thiếu đuôi), abc.com (thiếu @)
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if not re.match(email_pattern, email):
            return False, "Email không hợp lệ (Ví dụ đúng: ten@gmail.com)"

        # 4. Validate Phone (10 số, bắt đầu bằng 0)
        phone_pattern = r'^0\d{9}$'
        if not re.match(phone_pattern, phone):
            return False, "SĐT không hợp lệ (Phải đủ 10 số, bắt đầu bằng 0)."

        # 5. Kiểm tra trùng Email
        if self.db.fetch_one("SELECT User_ID FROM User WHERE Email = %s", (email,)): 
            return False, f"Lỗi: Email '{email}' đã được sử dụng."

        # 6. Kiểm tra trùng Số điện thoại
        if self.db.fetch_one("SELECT User_ID FROM User WHERE Phone = %s", (phone,)):
            return False, f"Lỗi: Số điện thoại '{phone}' đã được sử dụng."

        # 7. Tạo ID và Lưu
        while True:
            new_id = f"U{random.randint(100, 999)}"
            if not self.db.fetch_one("SELECT User_ID FROM User WHERE User_ID = %s", (new_id,)): break
        
        sql = "INSERT INTO User (User_ID, Full_Name, Email, Pass, Phone, Name_Role) VALUES (%s, %s, %s, %s, %s, 'Member')"
        if self.db.execute(sql, (new_id, name, email, password, phone)): 
            return True, "Đăng ký thành công! Hãy đăng nhập."
        return False, "Lỗi kết nối Database."

    def update_profile(self, user_id, name, phone, new_pass=None):
        name = name.strip()
        phone = phone.strip()
        
        if not name: return False, "Tên không được để trống."
        if not re.match(r'^0\d{9}$', phone): return False, "SĐT sai định dạng (10 số)."

        # Kiểm tra trùng SĐT khi sửa (trừ chính mình ra)
        existing_phone = self.db.fetch_one("SELECT User_ID FROM User WHERE Phone = %s", (phone,))
        if existing_phone and existing_phone['User_ID'] != user_id:
            return False, "Số điện thoại này đã được tài khoản khác sử dụng."

        if new_pass:
            if len(new_pass.strip()) < 1: return False, "Mật khẩu mới không hợp lệ."
            sql = "UPDATE User SET Full_Name=%s, Phone=%s, Pass=%s WHERE User_ID=%s"
            params = (name, phone, new_pass, user_id)
        else:
            sql = "UPDATE User SET Full_Name=%s, Phone=%s WHERE User_ID=%s"
            params = (name, phone, user_id)
            
        if self.db.execute(sql, params):
            self.current_user.full_name = name
            self.current_user.phone = phone
            return True, "Cập nhật hồ sơ thành công!"
        return False, "Lỗi cập nhật."

    def logout(self): self.current_user = None

    def check_email_exist(self, email):
        return self.db.fetch_one("SELECT User_ID FROM User WHERE Email = %s", (email,)) is not None

    def update_password(self, email, new_pass):
        if not new_pass.strip(): return False
        return self.db.execute("UPDATE User SET Pass = %s WHERE Email = %s", (new_pass, email))