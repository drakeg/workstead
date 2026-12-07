FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python manage.py collectstatic --noinput
CMD ["sh","-c","python manage.py migrate && exec gunicorn app.wsgi:application --bind 0.0.0.0:8000"]
