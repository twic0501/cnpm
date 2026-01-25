# 🏨 Noizee Hotel & Resort Management System

Phần mềm quản lý khách sạn toàn diện được xây dựng bằng **Python (CustomTkinter)** và **MySQL**.
Dự án bao gồm đầy đủ các phân hệ cho **Khách hàng (Guest/Member)**, **Lễ tân (Staff)** và **Quản trị viên (Admin)**.

![Screenshot](assets/images/banner.jpg)

## 🚀 Tính năng nổi bật

### 1. Khách hàng (Guest/Member)
* ✅ **Booking Online:** Tìm kiếm, lọc phòng theo ngày và hạng phòng.
* ✅ **Secure Payment:** Giả lập thanh toán qua QR Code ngân hàng.
* ✅ **User Profile:** Quản lý thông tin cá nhân và lịch sử đặt phòng.
* ✅ **Authentication:** Đăng ký, Đăng nhập, Quên mật khẩu (OTP giả lập).

### 2. Nhân viên (Staff Dashboard)
* ⚡ **Room Map:** Xem trạng thái phòng trực quan (Trống, Đang ở, Bảo trì).
* ⚡ **Walk-in Booking:** Check-in nhanh cho khách vãng lai tại quầy.
* ⚡ **Reservation Manager:** Quản lý danh sách Check-in / Check-out.

### 3. Quản trị viên (Admin Dashboard)
* 👑 **Room Management:** Cập nhật giá phòng và trạng thái bảo trì.
* 👑 **User Management:** Quản lý danh sách người dùng.
* 👑 **Statistics:** Báo cáo doanh thu và tổng đơn đặt phòng.

## 🛠️ Công nghệ sử dụng
* **Ngôn ngữ:** Python 3.9+
* **Giao diện (GUI):** CustomTkinter (Modern UI)
* **Cơ sở dữ liệu:** MySQL
* **Mô hình:** MVC (Model-View-Controller)
* **Containerization:** Docker & Docker Compose

## 📦 Cài đặt & Chạy thử

### Cách 1: Chạy trực tiếp (Khuyên dùng cho GUI)
1.  Clone dự án:
    ```bash
    git clone [https://github.com/twic0501/NoizeeHotel.git](https://github.com/twic0501/NoizeeHotel.git)
    cd NoizeeHotel
    ```
2.  Cài đặt thư viện:
    ```bash
    pip install -r requirements.txt
    ```
3.  Cấu hình Database:
    * Import file `sql_script/schema.sql` vào MySQL Workbench.
    * Sửa file `src/config.py` nếu cần thiết.
4.  Chạy ứng dụng:
    ```bash
    python run_gui.py
    ```

### Cách 2: Chạy với Docker (Backend & DB)
```bash
docker-compose up --build