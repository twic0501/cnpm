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
        # 1. Xử lý dữ liệu đầu vào
        name = name.strip()
        email = email.strip()
        password = password.strip()
        phone = phone.strip()

        # 2. Kiểm tra thông tin trống
        if not name: return False, "Lỗi: Thiếu 'Họ tên'."
        if not email: return False, "Lỗi: Thiếu 'Email'."
        if not password: return False, "Lỗi: Thiếu 'Mật khẩu'."
        if not phone: return False, "Lỗi: Thiếu 'Số điện thoại'."

        # 3. Validate Email (Chuẩn quốc tế: ten@domain.duoi)
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            return False, "Email không hợp lệ (Ví dụ đúng: ten@gmail.com)"

        # 4. Validate Phone (10 số, bắt đầu bằng 0)
        phone_pattern = r'^0\d{9}$'
        if not re.match(phone_pattern, phone):
            return False, "SĐT không hợp lệ (Phải đủ 10 số, bắt đầu bằng 0)."

        # 5. Kiểm tra trùng Email
        if self.db.fetch_one("SELECT User_ID FROM User WHERE Email = %s", (email,)): 
            return False, f"Lỗi: Email '{email}' đã được đăng ký."

        # 6. [QUAN TRỌNG] Kiểm tra trùng Số điện thoại
        if self.db.fetch_one("SELECT User_ID FROM User WHERE Phone = %s", (phone,)):
            return False, f"Lỗi: Số điện thoại '{phone}' đã được đăng ký."

        # 7. Tạo ID và Lưu
        while True:
            new_id = f"U{random.randint(100, 999)}"
            if not self.db.fetch_one("SELECT User_ID FROM User WHERE User_ID = %s", (new_id,)): break
        
        sql = "INSERT INTO User (User_ID, Full_Name, Email, Pass, Phone, Name_Role) VALUES (%s, %s, %s, %s, %s, 'Member')"
        if self.db.execute(sql, (new_id, name, email, password, phone)): 
            return True, "Đăng ký thành công! Hãy đăng nhập."
        return False, "Lỗi kết nối Database."

    def update_profile(self, user_id, new_name, new_phone, new_pass):
        # Lấy dữ liệu cũ để so sánh
        current_data = self.db.fetch_one("SELECT * FROM User WHERE User_ID=%s", (user_id,))
        if not current_data: return False, "Lỗi: Không tìm thấy User."

        # Logic: Nếu ô nhập mới để trống -> Giữ nguyên dữ liệu cũ
        final_name = new_name.strip() if new_name and new_name.strip() else current_data['Full_Name']
        final_phone = new_phone.strip() if new_phone and new_phone.strip() else current_data['Phone']
        final_pass = new_pass.strip() if new_pass and new_pass.strip() else current_data['Pass']

        # Validate nếu SĐT thay đổi
        if final_phone != current_data['Phone']:
            if not re.match(r'^0\d{9}$', final_phone): 
                return False, "SĐT mới không hợp lệ."
            # Check trùng SĐT với người khác
            exist = self.db.fetch_one("SELECT User_ID FROM User WHERE Phone=%s AND User_ID!=%s", (final_phone, user_id))
            if exist: return False, "SĐT này đã được người khác sử dụng."

        # Thực hiện Update
        sql = "UPDATE User SET Full_Name=%s, Phone=%s, Pass=%s WHERE User_ID=%s"
        if self.db.execute(sql, (final_name, final_phone, final_pass, user_id)):
            # Cập nhật lại session hiện tại để giao diện hiển thị đúng ngay lập tức
            self.current_user.full_name = final_name
            self.current_user.phone = final_phone
            return True, "Cập nhật thành công!"
        
        return False, "Không có thay đổi nào hoặc lỗi DB."

    def logout(self): self.current_user = None

    def check_email_exist(self, email):
        return self.db.fetch_one("SELECT User_ID FROM User WHERE Email = %s", (email,)) is not None

    def update_password(self, email, new_pass):
        if not new_pass.strip(): return False
        return self.db.execute("UPDATE User SET Pass = %s WHERE Email = %s", (new_pass, email))