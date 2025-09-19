# Dockerfile
FROM python:3.11-slim

# تثبيت FFmpeg والمتطلبات النظام
RUN apt-get update && apt-get install -y \
    ffmpeg \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# إنشاء مستخدم غير جذر
RUN useradd --create-home --shell /bin/bash botuser

# تعيين مجلد العمل
WORKDIR /app

# نسخ متطلبات Python
COPY requirements.txt .

# تثبيت متطلبات Python
RUN pip install --no-cache-dir -r requirements.txt

# نسخ كود التطبيق
COPY . .

# إنشاء مجلد التنزيل
RUN mkdir -p downloads && chown -R botuser:botuser /app

# التبديل للمستخدم غير الجذر
USER botuser

# تعيين متغيرات البيئة
ENV PYTHONPATH=/app
ENV DOWNLOAD_DIR=/app/downloads

# فتح المنفذ (إذا كان هناك واجهة ويب)
EXPOSE 8000

# أمر التشغيل
CMD ["python", "main.py"]


