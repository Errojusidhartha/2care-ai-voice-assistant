from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from datetime import date, time
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_db
from agent.tools import (
    book_appointment,
    cancel_appointment,
    reschedule_appointment,
    check_availability,
)

router = APIRouter(prefix="/appointments", tags=["appointments"])


class BookRequest(BaseModel):
    patient_id: str
    doctor_id: str
    doctor_name: str
    date: date
    time: time
    notes: str | None = None


class CancelRequest(BaseModel):
    appointment_id: str
    patient_id: str


class RescheduleRequest(BaseModel):
    appointment_id: str
    patient_id: str
    new_date: date
    new_time: time


@router.post("/book")
async def book(req: BookRequest, db: AsyncSession = Depends(get_db)):
    result = await book_appointment(
        db, req.patient_id, req.doctor_id, req.doctor_name, req.date, req.time, req.notes
    )
    if not result["success"]:
        raise HTTPException(status_code=409, detail=result)
    return result


@router.post("/cancel")
async def cancel(req: CancelRequest, db: AsyncSession = Depends(get_db)):
    result = await cancel_appointment(db, req.appointment_id, req.patient_id)
    if not result["success"]:
        raise HTTPException(status_code=404, detail=result)
    return result


@router.post("/reschedule")
async def reschedule(req: RescheduleRequest, db: AsyncSession = Depends(get_db)):
    result = await reschedule_appointment(
        db, req.appointment_id, req.patient_id, req.new_date, req.new_time
    )
    if not result["success"]:
        raise HTTPException(status_code=409, detail=result)
    return result


@router.get("/availability")
async def availability(doctor_id: str, date: date, db: AsyncSession = Depends(get_db)):
    return await check_availability(db, doctor_id, date)
