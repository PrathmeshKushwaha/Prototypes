from kafka import KafkaConsumer
import json
import psycopg2

# ---------------------------
# POSTGRES CONNECTION
# ---------------------------
conn = psycopg2.connect(
    dbname="salesdb",
    user="postgres",
    password="sirius",
    host="localhost",
    port="5432"
)

cursor = conn.cursor()

# ---------------------------
# KAFKA CONSUMER
# ---------------------------
consumer = KafkaConsumer(
    "sales_data",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="sales-consumer-group",
    value_deserializer=lambda x: json.loads(x.decode("utf-8"))
)

print("Consumer started... Listening to sales_data topic")

# ---------------------------
# STREAM PROCESSING LOOP
# ---------------------------
for message in consumer:
    data = message.value

    product = data["product"]
    price = data["price"]
    quantity = data["quantity"]

    try:
        cursor.execute(
            """
            INSERT INTO sales_raw (product, price, quantity)
            VALUES (%s, %s, %s)
            """,
            (product, price, quantity)
        )
        conn.commit()

        print(f"Inserted into DB: {data}")

    except Exception as e:
        print("Error inserting:", e)
        conn.rollback()