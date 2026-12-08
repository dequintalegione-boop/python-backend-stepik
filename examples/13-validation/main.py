from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field


class BookingInput(BaseModel):
    slot: str = Field(pattern=r"^[A-Z][0-9]{2}$")
    participant: str = Field(min_length=1, max_length=50)


def make_app():
    app = FastAPI(title="CRUD lab")
    entries = {}
    next_id = 1

    @app.get("/slots")
    def list_slots():
        return [{"id": "Y01", "free": 2 - len(entries)}]

    @app.post("/bookings", status_code=201)
    def create(data: BookingInput):
        nonlocal next_id
        if data.slot != "Y01":
            raise HTTPException(404, "slot unavailable")
        if any(data.participant == x.participant for x in entries.values()):
            raise HTTPException(409, "participant already booked")
        if len(entries) >= 2:
            raise HTTPException(409, "slot full")
        booking_id = next_id
        next_id += 1
        entries[booking_id] = data
        return {"id": booking_id, **data.model_dump()}

    @app.get("/bookings/{booking_id}")
    def get_booking(booking_id: int):
        if booking_id not in entries:
            raise HTTPException(404, "booking not found")
        return {"id": booking_id, **entries[booking_id].model_dump()}

    @app.delete("/bookings/{booking_id}", status_code=204)
    def delete(booking_id: int):
        if entries.pop(booking_id, None) is None:
            raise HTTPException(404, "booking not found")
        return Response(status_code=204)

    return app


app = make_app()
