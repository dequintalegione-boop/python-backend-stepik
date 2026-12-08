"""Shared connection and routing for a dedicated local RabbitMQ lab."""
import os
import pika


def connect():
    return pika.BlockingConnection(pika.ConnectionParameters(
        "127.0.0.1", port=int(os.environ.get("AMQP_PORT", "5672")), socket_timeout=5
    ))


def prepare(channel):
    channel.exchange_declare(exchange="bookings", exchange_type="direct", durable=True)
    channel.queue_declare(queue="notices", durable=True)
    channel.queue_bind(queue="notices", exchange="bookings", routing_key="booking.confirmed")
