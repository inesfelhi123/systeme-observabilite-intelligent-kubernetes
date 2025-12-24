from fastapi import FastAPI, Request, HTTPException
from aiokafka import AIOKafkaProducer
from contextlib import asynccontextmanager
import asyncio, json, os

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "test-logs")

producer: AIOKafkaProducer = None

async def wait_for_kafka(broker: str, retries: int = 10, delay: int = 3):
    for i in range(retries):
        try:
            test_producer = AIOKafkaProducer(bootstrap_servers=broker)
            await test_producer.start()
            await test_producer.stop()
            return
        except Exception:
            print(f"Kafka not ready, retry {i+1}/{retries} ...")
            await asyncio.sleep(delay)
    raise RuntimeError("Kafka is not reachable")

@asynccontextmanager
async def lifespan(app: FastAPI):
    global producer
    await wait_for_kafka(KAFKA_BROKER)
    producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BROKER)
    await producer.start()
    print("Kafka producer started")
    try:
        yield
    finally:
        if producer:
            print("Stopping Kafka producer...")
            await producer.stop()
            print("Kafka producer stopped")

app = FastAPI(title="Kafka Log Gateway", lifespan=lifespan)

@app.post("/v1/logs")
async def receive_log(request: Request):
    try:
        log_data = await request.json()
        global producer
        await producer.send_and_wait(KAFKA_TOPIC, json.dumps(log_data).encode())
        return {"status": "success", "message": "Log sent to Kafka"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
