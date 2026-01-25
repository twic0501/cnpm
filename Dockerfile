# 1. Dùng Python 3.9 bản nhẹ
FROM python:3.9-slim

# 2. Thiết lập thư mục làm việc trong container
WORKDIR /app

# 3. Cài đặt các thư viện hệ thống cần thiết (để cài mysql-connector)
RUN apt-get update && apt-get install -y \
    pkg-config \
    default-libmysqlclient-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 4. Copy file thư viện và cài đặt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy toàn bộ code vào container
COPY . .

# 6. Lệnh chạy mặc định (Chạy file console)
CMD ["python", "run_console.py"]