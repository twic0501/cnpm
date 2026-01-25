-- 1. Tạo Database
CREATE DATABASE IF NOT EXISTS hotel;
USE hotel;

-- 2. Bảng RoomType (Dựa trên Class Diagram: RoomType)
-- Quan hệ 1-n với Room
CREATE TABLE IF NOT EXISTS RoomTypes (
    Type_ID CHAR(10) PRIMARY KEY,       -- Khớp PK trong hình ERD
    Type_Name VARCHAR(50) NOT NULL,
    Overnight_price DECIMAL(10, 2) NOT NULL,
    maxGuests INT NOT NULL,
    Description TEXT,
    Amenities VARCHAR(255)
);

-- 3. Bảng Room (Dựa trên Class Diagram: Room)
-- Quan hệ n-1 với RoomType
CREATE TABLE IF NOT EXISTS Room (
    Room_ID CHAR(10) PRIMARY KEY,       -- Khớp PK trong hình ERD
    Type_ID CHAR(10),                   -- Khóa ngoại FK
    Room_Num CHAR(10) NOT NULL,
    Status_room VARCHAR(20) DEFAULT 'Active', -- Active, Maintenance, Inactive
    FOREIGN KEY (Type_ID) REFERENCES RoomTypes(Type_ID) ON DELETE SET NULL
);

-- 4. Bảng User (Dựa trên Class Diagram: User và các lớp con Customer, Staff, Admin)
-- Trong thiết kế DB quan hệ, ta gộp inheritance vào 1 bảng và dùng cột Role để phân biệt
CREATE TABLE IF NOT EXISTS User (
    User_ID CHAR(10) PRIMARY KEY,       -- Khớp PK trong hình ERD
    Full_Name VARCHAR(50) NOT NULL,
    Email VARCHAR(50) UNIQUE NOT NULL,
    Pass VARCHAR(50) NOT NULL,          -- Lưu ý: Thực tế nên hash password
    Phone CHAR(15),
    Name_Role VARCHAR(20) NOT NULL      -- Guest, Member, Staff, Admin
);

-- 5. Bảng Booking (Dựa trên Class Diagram: Booking)
-- Quan hệ: User (1) - (0..*) Booking, Room (1) - (0..*) Booking
CREATE TABLE IF NOT EXISTS Booking (
    Booking_ID CHAR(20) PRIMARY KEY,    -- Khớp PK trong hình ERD
    User_ID CHAR(10) NOT NULL,
    Room_ID CHAR(10) NOT NULL,
    Check_in DATE NOT NULL,
    Check_out DATE NOT NULL,
    price DECIMAL(10, 2),               -- Tính toán từ RoomType price
    Status_Book VARCHAR(20) DEFAULT 'New', -- NEW, CONFIRMED, CHECKED_IN, COMPLETED, CANCELLED
    Booking_Date DATE DEFAULT (CURRENT_DATE),
    Receiver_Name VARCHAR(50),          -- Người nhận phòng thực tế
    Receiver_Phone CHAR(15),
    FOREIGN KEY (User_ID) REFERENCES User(User_ID),
    FOREIGN KEY (Room_ID) REFERENCES Room(Room_ID)
);

-- 6. Bảng Payment (Dựa trên Class Diagram: Payment)
-- Quan hệ: Booking (1) - (0..1) Payment
CREATE TABLE IF NOT EXISTS Payment (
    Payment_ID CHAR(20) PRIMARY KEY,
    Booking_ID CHAR(20) UNIQUE NOT NULL, -- Một booking chỉ có 1 thanh toán thành công
    Payment_method VARCHAR(20),          -- Cash, Online, Credit Card
    Total_Price DECIMAL(10, 2),
    Status_payment VARCHAR(20),          -- PENDING, SUCCESS, FAILED
    Transaction_ID VARCHAR(50),          -- Mã giao dịch ngân hàng
    Payment_date DATE,
    FOREIGN KEY (Booking_ID) REFERENCES Booking(Booking_ID)
);

-- --- DATA MẪU (Dữ liệu giả lập để test chức năng) ---

-- Thêm RoomTypes
INSERT INTO RoomTypes (Type_ID, Type_Name, Overnight_price, maxGuests, Description, Amenities) VALUES
('RT01', 'Standard', 500000, 2, 'Phòng tiêu chuẩn giá rẻ', 'Wifi, TV'),
('RT02', 'Deluxe', 1200000, 2, 'Phòng cao cấp view biển', 'Wifi, TV, AC, Minibar'),
('RT03', 'Suite', 2500000, 4, 'Phòng hạng sang cho gia đình', 'Full Amenities');

-- Thêm Room
INSERT INTO Room (Room_ID, Type_ID, Room_Num, Status_room) VALUES
('R101', 'RT01', '101', 'Active'),
('R102', 'RT01', '102', 'Active'),
('R201', 'RT02', '201', 'Active'),
('R301', 'RT03', '301', 'Maintenance'); -- Đang bảo trì để test logic lọc phòng

-- Thêm User (Admin, Staff, Member)
INSERT INTO User (User_ID, Full_Name, Email, Pass, Phone, Name_Role) VALUES
('U001', 'System Admin', 'admin@noizee.com', 'admin123', '0909000001', 'Admin'),
('U002', 'Le Tan A', 'staff@noizee.com', 'staff123', '0909000002', 'Staff'),
('U003', 'Nguyen Van Khach', 'member@gmail.com', '123456', '0912345678', 'Member');
USE hotel;

-- 1. Tắt kiểm tra khóa ngoại để xóa dữ liệu cũ sạch sẽ
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE Booking;    -- Xóa hết đơn đặt phòng cũ
TRUNCATE TABLE Room;       -- Xóa hết phòng cũ
TRUNCATE TABLE RoomTypes;  -- Xóa hết loại phòng cũ
SET FOREIGN_KEY_CHECKS = 1;

-- 2. Tạo 3 Hạng phòng (RoomTypes) với giá khác nhau
-- Lưu ý: Type_Name đặt tên tiếng Anh để khớp với logic code Python (Standard, Deluxe, Suite)
INSERT INTO RoomTypes (Type_ID, Type_Name, Overnight_price, maxGuests, Description, Amenities) VALUES
('RT01', 'Standard Double', 850000.00, 2, 'Phòng tiêu chuẩn ấm cúng, phù hợp cho cặp đôi.', 'WiFi, TV, AC'),
('RT02', 'Deluxe Ocean', 1500000.00, 2, 'Phòng cao cấp hướng biển, không gian thoáng đãng.', 'WiFi, TV 4K, Minibar, Ban công'),
('RT03', 'Family Suite', 3200000.00, 4, 'Căn hộ hạng sang rộng rãi cho cả gia đình.', 'Full Option, Bếp, Phòng khách, Bồn tắm');

-- 3. Tạo 6 Phòng (Room) chia đều cho các hạng
-- Tầng 1: Standard (Giá rẻ)
INSERT INTO Room (Room_ID, Type_ID, Room_Num, Status_room) VALUES
('R101', 'RT01', '101', 'Active'),
('R102', 'RT01', '102', 'Active');

-- Tầng 2: Deluxe (Giá trung bình)
INSERT INTO Room (Room_ID, Type_ID, Room_Num, Status_room) VALUES
('R201', 'RT02', '201', 'Active'),
('R202', 'RT02', '202', 'Active');

-- Tầng 3: Suite (Giá cao - VIP)
INSERT INTO Room (Room_ID, Type_ID, Room_Num, Status_room) VALUES
('R301', 'RT03', '301', 'Active'),
('R302', 'RT03', '302', 'Maintenance'); -- Để 1 phòng bảo trì để test chức năng lọc phòng

-- Kiểm tra lại kết quả
SELECT r.Room_Num, t.Type_Name, t.Overnight_price, r.Status_room 
FROM Room r 
JOIN RoomTypes t ON r.Type_ID = t.Type_ID
ORDER BY r.Room_Num;