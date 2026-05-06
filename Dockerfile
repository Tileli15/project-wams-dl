FROM python:3.12-slim

# System dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --timeout=1000 \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    -r requirements.txt

# Copy project
COPY . .

# ===== الإصلاح الرئيسي =====
# collectstatic يحتاج SECRET_KEY وإلا يرفض التشغيل
# نعطيه قيمة مؤقتة فقط لوقت البناء
ENV SECRET_KEY=temp-build-key-not-used-in-production
ENV DJANGO_SETTINGS_MODULE=project1.settings
ENV DATABASE_URL=sqlite:////tmp/temp.db

# الآن collectstatic بدون || true — إذا فشل نريد أن نعرف
RUN python manage.py collectstatic --noinput

# Expose port
EXPOSE 8000

# Start Gunicorn
CMD ["gunicorn", "project1.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--timeout", "120", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]