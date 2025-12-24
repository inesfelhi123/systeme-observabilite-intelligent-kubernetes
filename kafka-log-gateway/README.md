# Kafka Log Gateway

FastAPI service to receive logs from the collector and send them to Kafka.

## Endpoints
POST /logs -> Receive a JSON log and send it to a Kafka topic

## Environment Variables
 KAFKA_BROKER : Kafka broker address (default: localhost:9092)
 KAFKA_TOPIC : Kafka topic name (default: test-logs)