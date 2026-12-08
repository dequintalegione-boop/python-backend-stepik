import json
from broker import connect, prepare

with connect() as connection:
    channel = connection.channel()
    prepare(channel)
    delivery, properties, body = channel.basic_get(queue="notices", auto_ack=False)
    if delivery is None:
        print("Очередь пуста")
    else:
        try:
            event = json.loads(body)
            if not isinstance(event, dict) or event.get("version") != 1:
                raise ValueError("Unsupported event")
            booking_id = event["booking_id"]
        except (ValueError, KeyError, UnicodeError):
            channel.basic_nack(delivery.delivery_tag, requeue=False)
            print("Неподдерживаемое событие")
        else:
            print("Локальная учебная обработка:", booking_id)
            channel.basic_ack(delivery.delivery_tag)
