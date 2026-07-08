from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone

from database import Base, engine, get_db
from models import ParkingSlot
from schemas import ParkingSlotCreate, ParkingSlotResponse

app = FastAPI()

Base.metadata.create_all(bind=engine)


# ==============================
# 1. HÀM RESPONSE CHUNG
# ==============================

def api_response(
    request: Request,
    status_code: int,
    message: str,
    error,
    data
):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": request.url.path,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# ==============================
# 2. HÀM HELPER CHO PHẢN HỒI THÀNH CÔNG
# ==============================

def success_response(
    request: Request,
    status_code: int,
    message: str,
    data
):
    return api_response(
        request=request,
        status_code=status_code,
        message=message,
        error=None,
        data=data
    )


# ==============================
# 3. GLOBAL EXCEPTION HANDLERS
# ==============================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=api_response(
            request=request,
            status_code=422,
            message="Validation Error",
            error=exc.errors(),
            data=None
        )
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException
):
    return JSONResponse(
        status_code=exc.status_code,
        content=api_response(
            request=request,
            status_code=exc.status_code,
            message=exc.detail,
            error="HTTP Exception",
            data=None
        )
    )


# ==============================
# 4. API THÊM MỚI VỊ TRÍ ĐỖ XE
# ==============================

@app.post("/parking-slots", status_code=status.HTTP_201_CREATED)
def create_parking_slot(
    parking: ParkingSlotCreate,
    request: Request,
    db: Session = Depends(get_db)
):

    new_slot = ParkingSlot(**parking.model_dump())

    try:
        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)

        return success_response(
            request=request,
            status_code=201,
            message="Thêm vị trí đỗ xe thành công",
            data=ParkingSlotResponse.model_validate(new_slot).model_dump()
        )

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail="Slot code already exists"
        )

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Database error"
        )


# ==============================
# 5. API LẤY DANH SÁCH
# ==============================

@app.get("/parking-slots")
def get_all_parking_slots(
    request: Request,
    db: Session = Depends(get_db)
):

    slots = db.query(ParkingSlot).all()

    data = [
        ParkingSlotResponse.model_validate(slot).model_dump()
        for slot in slots
    ]

    return success_response(
        request=request,
        status_code=200,
        message="Lấy danh sách vị trí đỗ xe thành công",
        data=data
    )


# ==============================
# 6. API LẤY CHI TIẾT
# ==============================

@app.get("/parking-slots/{slot_id}")
def get_parking_slot(
    slot_id: int,
    request: Request,
    db: Session = Depends(get_db)
):

    slot = (
        db.query(ParkingSlot)
        .filter(ParkingSlot.id == slot_id)
        .first()
    )

    if slot is None:
        raise HTTPException(
            status_code=404,
            detail="Parking slot not found"
        )

    return success_response(
        request=request,
        status_code=200,
        message="Lấy thông tin vị trí đỗ xe thành công",
        data=ParkingSlotResponse.model_validate(slot).model_dump()
    )

