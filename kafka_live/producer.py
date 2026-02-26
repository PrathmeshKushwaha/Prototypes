from kafka import KafkaProducer
import json, time, random

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

products = ["Laptop","Phone","Tablet","Headphones"]

while True:
    data = {
        "product": random.choice(products),
        "price": random.randint(500, 5000),
        "quantity": random.randint(1,5)
    }

    producer.send("sales_data", data)
    print("Sent:", data)
    time.sleep(1)
