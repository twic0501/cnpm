# src/config.py
import os
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_CONFIG = {
    'host': DB_HOST,
    'user': 'root',
    'password': '2549',  
    'database': 'hotel'
}