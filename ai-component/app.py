import os
import json
from datetime import datetime
import asyncio
from aiokafka import AIOKafkaConsumer
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from utils.enrich_logs_with_ai import enrich_logs_with_ai
from contextlib import asynccontextmanager
import socket
import time


# Configuration
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "test-logs")
COLLECTOR_URL = os.getenv("COLLECTOR_URL", "http://localhost:4318/v1/logs")

logs_memory = []
consumer_task = None

# Function to wait for Kafka availability
def wait_for_kafka(host: str, port: int, timeout: int = 30):
    start = time.time()
    while time.time() - start < timeout:
        try:
            with socket.create_connection((host, port), timeout=1):
                print(f"Connected to Kafka at {host}:{port}")
                return
        except OSError:
            print(f"Waiting for Kafka at {host}:{port}...")
            time.sleep(1)
    raise RuntimeError(f"Kafka at {host}:{port} not reachable")

# FastAPI app + lifespan context
@asynccontextmanager
async def lifespan(app: FastAPI):
    global consumer_task
    # Wait for Kafka before starting the consumer
    host, port = KAFKA_BROKER.split(":")
    wait_for_kafka(host, int(port))
    consumer_task = asyncio.create_task(consume_logs())
    try:
        yield
    finally:
        if consumer_task:
            consumer_task.cancel()
            try:
                await consumer_task
            except asyncio.CancelledError:
                pass

app = FastAPI(title="AI Microservice for Log Enrichment", lifespan=lifespan)

# Helper function to send logs to the collector
async def send_to_collector(log_data: dict):
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                COLLECTOR_URL,
                json=log_data,
                headers={"Content-Type": "application/json"},
                timeout=10.0
            )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending to collector: {str(e)}")

# FastAPI endpoints
@app.get("/logs")
async def show_logs():
    return {"logs_received": len(logs_memory), "logs": logs_memory[-10:]}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "ai-microservice",
        "collector_url": COLLECTOR_URL,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/")
async def root():
    return {
        "message": "AI Microservice for log enrichment",
        "endpoints": {
            "health": "/health",
            "show_logs": "/logs"
        }
    }

# Kafka consumer
async def consume_logs():
    consumer = AIOKafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        group_id="ai-consumer",
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        session_timeout_ms=30000
    )
    await consumer.start()
    try:
        async for msg in consumer:
            try:
                log = json.loads(msg.value.decode())
            except json.JSONDecodeError:
                print("Malformed Kafka message ignored")
                continue

            logs_memory.append(log)

            try:
                print(json.dumps(log, indent=4))
                enriched_json_str = enrich_logs_with_ai(log, tool_name="openrouter")
                enriched_data = json.loads(enriched_json_str)

                response = await send_to_collector(enriched_data)
                print(f"Log sent to collector, status: {response.status_code}")

            except Exception as e:
                print(f"Error enriching or sending log: {str(e)}")
    finally:
        await consumer.stop()


# Start FastAPI server
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
