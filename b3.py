from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field, field_validator
from typing import Optional

app = FastAPI(title="Co-working Space API")

desks = [
    {
        "id": 1,
        "desk_number": "DSK-A-01",
        "zone": "Zone A - Quiet Space",
        "price_per_day": 150000.0,
        "status": "AVAILABLE"
    },
    {
        "id": 2,
        "desk_number": "DSK-B-02",
        "zone": "Zone B - Creative",
        "price_per_day": 200000.0,
        "status": "AVAILABLE"
    },
    {
        "id": 3,
        "desk_number": "DSK-C-03",
        "zone": "Zone C - Panoramic",
        "price_per_day": 250000.0,
        "status": "MAINTENANCE"
    }
]

bookings = [
    {
        "id": 1,
        "desk_id": 1,
        "customer_name": "Nguyen Van A",
        "booking_date": "2026-07-01",
        "payment_status": "PAID"
    }
]

DESK_STATUS = ["AVAILABLE", "UNAVAILABLE", "MAINTENANCE"]
PAYMENT_STATUS = ["PENDING", "PAID", "CANCELLED"]


class Desk(BaseModel):
    desk_number: str
    zone: str
    price_per_day: float = Field(gt=0)
    status: str

    @field_validator("status")
    @classmethod
    def validate_status(cls, value):
        if value not in DESK_STATUS:
            raise ValueError("Invalid desk status")
        return value


class Booking(BaseModel):
    desk_id: int
    customer_name: str = Field(min_length=2, max_length=100)
    booking_date: str
    payment_status: str

    @field_validator("payment_status")
    @classmethod
    def validate_payment(cls, value):
        if value not in PAYMENT_STATUS:
            raise ValueError("Invalid payment status")
        return value


@app.get("/")
def home():
    return {"message": "Co-working Space API"}


@app.post("/desks")
def create_desk(desk: Desk):

    for d in desks:
        if d["desk_number"] == desk.desk_number:
            raise HTTPException(
                status_code=400,
                detail="Desk number already exists"
            )

    new_desk = desk.model_dump()
    new_desk["id"] = max([d["id"] for d in desks], default=0) + 1

    desks.append(new_desk)

    return new_desk


@app.get("/desks")
def get_desks(
        zone_keyword: Optional[str] = None,
        max_price: Optional[float] = None,
        status: Optional[str] = None
):

    result = desks

    if zone_keyword:
        result = [
            d for d in result
            if zone_keyword.lower() in d["zone"].lower()
        ]

    if max_price is not None:
        result = [
            d for d in result
            if d["price_per_day"] <= max_price
        ]

    if status:
        result = [
            d for d in result
            if d["status"] == status
        ]

    return result


@app.get("/desks/{desk_id}")
def get_desk(desk_id: int):

    for desk in desks:
        if desk["id"] == desk_id:
            return desk

    raise HTTPException(
        status_code=404,
        detail="Desk not found"
    )


@app.put("/desks/{desk_id}")
def update_desk(desk_id: int, desk: Desk):

    for index, old in enumerate(desks):

        if old["id"] == desk_id:

            for other in desks:
                if other["id"] != desk_id and other["desk_number"] == desk.desk_number:
                    raise HTTPException(
                        status_code=400,
                        detail="Desk number already exists"
                    )

            updated = desk.model_dump()
            updated["id"] = desk_id

            desks[index] = updated

            return updated

    raise HTTPException(
        status_code=404,
        detail="Desk not found"
    )


@app.delete("/desks/{desk_id}", status_code=204)
def delete_desk(desk_id: int):

    for index, desk in enumerate(desks):
        if desk["id"] == desk_id:
            desks.pop(index)
            return Response(status_code=204)

    raise HTTPException(
        status_code=404,
        detail="Desk not found"
    )


@app.post("/bookings", status_code=201)
def create_booking(booking: Booking):

    desk = None

    for d in desks:
        if d["id"] == booking.desk_id:
            desk = d
            break

    if desk is None:
        raise HTTPException(
            status_code=404,
            detail="Desk not found"
        )

    if desk["status"] != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="Desk is not available"
        )

    for b in bookings:
        if (
            b["desk_id"] == booking.desk_id and
            b["booking_date"] == booking.booking_date
        ):
            raise HTTPException(
                status_code=400,
                detail="Desk already booked on this date"
            )

    new_booking = booking.model_dump()
    new_booking["id"] = max([b["id"] for b in bookings], default=0) + 1

    bookings.append(new_booking)

    return new_booking


@app.get("/bookings")
def get_bookings():
    return bookings