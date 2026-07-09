from fastapi import FastAPI, Depends, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone
from typing import Optional, Any
import models
import schemas
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_standard_response(status_code: int, message: str, error: Optional[str], data: Any, path: str) -> JSONResponse:
    content = {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    }
    return JSONResponse(status_code=status_code, content=content)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    error_msg = errors[0]["msg"] if errors else "Validation Error"
    return create_standard_response(
        status_code=status.HTTP_400_BAD_REQUEST,
        message=error_msg,
        error="Bad Request",
        data=None,
        path=request.url.path
    )

@app.post("/boarding-slots", response_model=schemas.StandardResponse)
def create_boarding_slot(request: Request, slot_in: schemas.BoardingSlotCreate, db: Session = Depends(get_db)):
    db_slot = models.BoardingSlot(**slot_in.model_dump())
    try:
        db.add(db_slot)
        db.commit()
        db.refresh(db_slot)
        data_res = schemas.BoardingSlotResponse.from_attrib(db_slot).model_dump()
        return create_standard_response(
            status_code=status.HTTP_201_CREATED,
            message="Thêm mới khoang lưu trú thành công",
            error=None,
            data=data_res,
            path=request.url.path
        )
    except IntegrityError:
        db.rollback()
        return create_standard_response(
            status_code=status.HTTP_400_BAD_REQUEST,
            message="Slot number already exists",
            error="Bad Request",
            data=None,
            path=request.url.path
        )
    except Exception:
        db.rollback()
        return create_standard_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Lỗi hệ thống khi thêm mới dữ liệu",
            error="Internal Server Error",
            data=None,
            path=request.url.path
        )

@app.get("/boarding-slots", response_model=schemas.StandardResponse)
def get_all_boarding_slots(request: Request, db: Session = Depends(get_db)):
    slots = db.query(models.BoardingSlot).all()
    data_res = [schemas.BoardingSlotResponse.from_attrib(s).model_dump() for s in slots]
    return create_standard_response(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách thành công",
        error=None,
        data=data_res,
        path=request.url.path
    )

@app.get("/boarding-slots/{slot_id}", response_model=schemas.StandardResponse)
def get_boarding_slot(slot_id: int, request: Request, db: Session = Depends(get_db)):
    slot = db.query(models.BoardingSlot).filter(models.BoardingSlot.id == slot_id).first()
    if not slot:
        return create_standard_response(
            status_code=status.HTTP_404_NOT_FOUND,
            message=f"Không tìm thấy khoang lưu trú với id {slot_id}",
            error="Not Found",
            data=None,
            path=request.url.path
        )
    data_res = schemas.BoardingSlotResponse.from_attrib(slot).model_dump()
    return create_standard_response(
        status_code=status.HTTP_200_OK,
        message="Lấy chi tiết thông tin thành công",
        error=None,
        data=data_res,
        path=request.url.path
    )

@app.put("/boarding-slots/{slot_id}", response_model=schemas.StandardResponse)
def update_boarding_slot(slot_id: int, request: Request, slot_in: schemas.BoardingSlotUpdate, db: Session = Depends(get_db)):
    slot = db.query(models.BoardingSlot).filter(models.BoardingSlot.id == slot_id).first()
    if not slot:
        return create_standard_response(
            status_code=status.HTTP_404_NOT_FOUND,
            message=f"Không tìm thấy khoang lưu trú với id {slot_id}",
            error="Not Found",
            data=None,
            path=request.url.path
        )
    
    update_data = slot_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(slot, key, value)
        
    try:
        db.commit()
        db.refresh(slot)
        data_res = schemas.BoardingSlotResponse.from_attrib(slot).model_dump()
        return create_standard_response(
            status_code=status.HTTP_200_OK,
            message="Cập nhật thông tin thành công",
            error=None,
            data=data_res,
            path=request.url.path
        )
    except IntegrityError:
        db.rollback()
        return create_standard_response(
            status_code=status.HTTP_400_BAD_REQUEST,
            message="Slot number already exists",
            error="Bad Request",
            data=None,
            path=request.url.path
        )
    except Exception:
        db.rollback()
        return create_standard_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Lỗi hệ thống khi cập nhật dữ liệu",
            error="Internal Server Error",
            data=None,
            path=request.url.path
        )

@app.delete("/boarding-slots/{slot_id}", response_model=schemas.StandardResponse)
def delete_boarding_slot(slot_id: int, request: Request, db: Session = Depends(get_db)):
    slot = db.query(models.BoardingSlot).filter(models.BoardingSlot.id == slot_id).first()
    if not slot:
        return create_standard_response(
            status_code=status.HTTP_404_NOT_FOUND,
            message=f"Không tìm thấy khoang lưu trú với id {slot_id}",
            error="Not Found",
            data=None,
            path=request.url.path
        )
    
    try:
        db.delete(slot)
        db.commit()
        return create_standard_response(
            status_code=status.HTTP_200_OK,
            message="Xóa khoang lưu trú khỏi hệ thống thành công",
            error=None,
            data=None,
            path=request.url.path
        )
    except Exception:
        db.rollback()
        return create_standard_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Lỗi hệ thống khi xóa dữ liệu",
            error="Internal Server Error",
            data=None,
            path=request.url.path
        )