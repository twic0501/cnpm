# src/database.py
import mysql.connector
from src.config import DB_CONFIG

class Database:
    def __init__(self):
        self.conn = None
        self.cursor = None

    def connect(self):
        try:
            self.conn = mysql.connector.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor(dictionary=True)
            return True
        except mysql.connector.Error as err:
            print(f"[DB Error] {err}")
            return False

    def close(self):
        if self.conn:
            self.conn.close()

    def fetch_all(self, query, params=None):
        if self.connect():
            self.cursor.execute(query, params or ())
            result = self.cursor.fetchall()
            self.close()
            return result
        return []

    def fetch_one(self, query, params=None):
        if self.connect():
            self.cursor.execute(query, params or ())
            result = self.cursor.fetchone()
            self.close()
            return result
        return None

    def execute(self, query, params=None):
        if self.connect():
            try:
                self.cursor.execute(query, params or ())
                self.conn.commit()
                self.close()
                return True
            except mysql.connector.Error as err:
                print(f"[SQL Error] {err}")
                self.close()
                return False
        return False