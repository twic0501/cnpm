# Dockerfile
FROM python:3.9-slim

# Cài đặt thư viện hệ thống cho Tkinter và MySQL
RUN apt-get update && apt-get install -y \
    python3-tk \
    tk-dev \
    libmysqlclient-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy và cài đặt thư viện Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ code
COPY . .

# Lệnh chạy mặc định
CMD ["python", "run_gui.py"]