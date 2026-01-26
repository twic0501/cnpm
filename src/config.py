# src/config.py
import os
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_CONFIG = {
    'host': DB_HOST,
    'user': 'root',
    'port': 3307,
    'password': '2549',  
    'database': 'DA'
}