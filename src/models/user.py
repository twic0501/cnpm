class User:
    def __init__(self, user_id, full_name, email, role, phone=None):
        self.user_id = user_id
        self.full_name = full_name
        self.email = email
        self.role = role
        self.phone = phone