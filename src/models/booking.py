# src/models/booking.py
class Booking:
    def __init__(self, booking_id, user_name, room_num, check_in, check_out, status):
        self.booking_id = booking_id
        self.user_name = user_name
        self.room_num = room_num
        self.check_in = check_in
        self.check_out = check_out
        self.status = status