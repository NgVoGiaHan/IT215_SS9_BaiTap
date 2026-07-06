from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Any, Optional
from datetime import datetime

app = FastAPI()

flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled", "created_at": "2026-07-01T06:00:00Z"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled", "created_at": "2026-07-01T07:30:00Z"}
]

class APIResponse(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any] = None
    error: Optional[Any] = None
    timestamp: str = datetime.now().isoformat()
    path: str

class FlightCreate(BaseModel):
    flight_number: str = Field(..., min_length=5, max_length=10)
    destination: str = Field(..., min_length=1)
    available_seats: int = Field(..., ge=1)

@app.get("/flights", response_model=APIResponse)
def get_flights(status: Optional[str] = Query(None)):
    filtered = [f for f in flights_db if f["status"] == status] if status else flights_db
    return APIResponse(
        statusCode=200,
        message="Lấy danh sách chuyến bay thành công!",
        data=filtered,
        error=None,
        timestamp=datetime.now().isoformat(),
        path="/flights"
    )

@app.post("/flights", response_model=APIResponse, status_code=201)
def create_flight(flight: FlightCreate):
    if any(f["flight_number"] == flight.flight_number for f in flights_db):
        return APIResponse(
            statusCode=400,
            message="Lỗi: Số hiệu chuyến bay này đã tồn tại trên hệ thống điều hành!",
            data=None,
            error="ERR-AIR-01: Flight number conflict in current active schedule database.",
            timestamp=datetime.now().isoformat(),
            path="/flights"
        )
    new_id = max(f["id"] for f in flights_db) + 1 if flights_db else 1
    new_flight = {
        "id": new_id,
        "flight_number": flight.flight_number,
        "destination": flight.destination,
        "available_seats": flight.available_seats,
        "status": "scheduled",
        "created_at": datetime.now().isoformat()
    }
    flights_db.append(new_flight)
    return APIResponse(
        statusCode=201,
        message="Khởi tạo chuyến bay mới thành công!",
        data=new_flight,
        error=None,
        timestamp=datetime.now().isoformat(),
        path="/flights"
    )

@app.delete("/flights/{flight_id}", response_model=APIResponse)
def delete_flight(flight_id: int):
    flight = next((f for f in flights_db if f["id"] == flight_id), None)
    if not flight:
        return APIResponse(
            statusCode=404,
            message="Lỗi: Không tìm thấy mã chuyến bay yêu cầu để hủy!",
            data=None,
            error="ERR-AIR-02: Target flight ID is missing from system scope.",
            timestamp=datetime.now().isoformat(),
            path=f"/flights/{flight_id}"
        )
    flights_db.remove(flight)
    return APIResponse(
        statusCode=200,
        message="Hủy chuyến bay thành công!",
        data=None,
        error=None,
        timestamp=datetime.now().isoformat(),
        path=f"/flights/{flight_id}"
    )
