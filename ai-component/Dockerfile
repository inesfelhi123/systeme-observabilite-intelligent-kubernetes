
FROM python:3.11-slim

WORKDIR /app


COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .


ENV KAFKA_BROKER=kafka:9092
ENV KAFKA_TOPIC=test-logs
ENV COLLECTOR_URL=http://localhost:4318/v1/logs


EXPOSE 5000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5000"]
