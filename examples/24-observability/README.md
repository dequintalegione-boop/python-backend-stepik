# Логи и наблюдаемость

`python logs.py` выводит две JSON-строки с общим request_id. Логгер разрешает только status и duration_ms среди дополнительных измерений. Для автоматической проверки восстановления смотри `test_failed_delivery_then_recovery` в [тестах итогового API](../26-booking-project/test_booking.py).
