from src.database import Database
import random # <--- QUAN TRỌNG

class AuthController:
    def __init__(self):
        self.db = Database()
        self.current_user = None

    def login(self, email, password):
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
            return True, "Login Successful!"
        return False, "Invalid Email or Password"

    def register(self, name, email, password, phone):
        if not name or not email or not password: return False, "Fill all fields"
        if self.db.fetch_one("SELECT User_ID FROM User WHERE Email = %s", (email,)): return False, "Email exists"

        while True:
            new_id = f"U{random.randint(100, 999)}"
            if not self.db.fetch_one("SELECT User_ID FROM User WHERE User_ID = %s", (new_id,)): break
        
        sql = "INSERT INTO User (User_ID, Full_Name, Email, Pass, Phone, Name_Role) VALUES (%s, %s, %s, %s, %s, 'Member')"
        if self.db.execute(sql, (new_id, name, email, password, phone)): return True, "Success!"
        return False, "Database Error"

    def logout(self): self.current_user = None

    def check_email_exist(self, email):
        return self.db.fetch_one("SELECT User_ID FROM User WHERE Email = %s", (email,)) is not None

    def update_password(self, email, new_pass):
        return self.db.execute("UPDATE User SET Pass = %s WHERE Email = %s", (new_pass, email))