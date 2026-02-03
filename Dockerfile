FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run migrations and start server (will be overridden by docker-compose for dev)
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "Alemeno2.wsgi:application"]
