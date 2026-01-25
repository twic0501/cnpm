# src/utils/image_loader.py
from PIL import Image
import customtkinter as ctk
import os

def load_local_image(filename, size=None):
    """
    Tải ảnh từ thư mục assets/images/
    """
    try:
        # Đường dẫn: assets/images/ten_file.jpg
        file_path = os.path.join("assets", "images", filename)
        
        # Mở ảnh bằng Pillow
        img_data = Image.open(file_path)
        
        # Trả về đối tượng ảnh của CustomTkinter
        return ctk.CTkImage(light_image=img_data, dark_image=img_data, size=size)
    except Exception as e:
        print(f"⚠️ Lỗi không tìm thấy ảnh '{filename}': {e}")
        # Trả về None để code giao diện tự xử lý (không crash app)
        return None