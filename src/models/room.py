# src/models/room.py
class Room:
    def __init__(self, room_id, room_num, type_name, price, status):
        self.room_id = room_id
        self.room_num = room_num
        self.type_name = type_name
        self.price = price
        self.status = status