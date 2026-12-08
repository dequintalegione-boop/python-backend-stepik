import json
from uuid import uuid4

import pika
from broker import connect, prepare

with connect() as connection:
    channel = connection.channel()
    prepare(channel)
    channel.confirm_delivery()
    event = {"event_id": str(uuid4()), "version": 1, "booking_id": "B42"}
    channel.basic_publish(
        exchange="bookings",
        routing_key="booking.confirmed",
        body=json.dumps(event).encode(),
        properties=pika.BasicProperties(content_type="application/json", delivery_mode=2),
        mandatory=True,
    )
    print("Публикация подтверждена:", event["event_id"])
