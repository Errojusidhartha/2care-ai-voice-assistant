from datetime import date, time, datetime
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, update
from database.models import Appointment, DoctorSchedule, AppointmentStatus
import uuid


async def check_availability(
    db: AsyncSession,
    doctor_id: str,
    target_date: date,
) -> dict:
    """Return available slots for a doctor on a given date."""
    result = await db.execute(
        select(DoctorSchedule).where(
            and_(
                DoctorSchedule.doctor_id == doctor_id,
                DoctorSchedule.date == target_date,
            )
        )
    )
    schedule = result.scalar_one_or_none()

    if not schedule:
        return {"available": False, "slots": [], "message": "No schedule found for this doctor on that date."}

    # Filter out already-booked slots
    booked_result = await db.execute(
        select(Appointment.time).where(
            and_(
                Appointment.doctor_id == doctor_id,
                Appointment.date == target_date,
                Appointment.status == AppointmentStatus.scheduled,
            )
        )
    )
    booked_times = {str(r[0])[:5] for r in booked_result.fetchall()}
    free_slots = [s for s in schedule.available_slots if s not in booked_times]

    return {
        "available": len(free_slots) > 0,
        "slots": free_slots,
        "doctor_name": schedule.doctor_name,
        "date": str(target_date),
    }


async def book_appointment(
    db: AsyncSession,
    patient_id: str,
    doctor_id: str,
    doctor_name: str,
    appt_date: date,
    appt_time: time,
    notes: Optional[str] = None,
) -> dict:
    """Book an appointment after conflict check."""
    # Conflict check
    conflict = await db.execute(
        select(Appointment).where(
            and_(
                Appointment.doctor_id == doctor_id,
                Appointment.date == appt_date,
                Appointment.time == appt_time,
                Appointment.status == AppointmentStatus.scheduled,
            )
        )
    )
    if conflict.scalar_one_or_none():
        avail = await check_availability(db, doctor_id, appt_date)
        alt = avail["slots"][:3] if avail["slots"] else []
        return {
            "success": False,
            "message": f"Slot {appt_time} is already booked.",
            "alternatives": alt,
        }

    appt = Appointment(
        id=uuid.uuid4(),
        patient_id=patient_id,
        doctor_id=doctor_id,
        doctor_name=doctor_name,
        date=appt_date,
        time=appt_time,
        status=AppointmentStatus.scheduled,
        notes=notes,
    )
    db.add(appt)
    await db.commit()
    await db.refresh(appt)

    return {
        "success": True,
        "appointment_id": str(appt.id),
        "doctor": doctor_name,
        "date": str(appt_date),
        "time": str(appt_time)[:5],
        "status": "scheduled",
    }


async def cancel_appointment(
    db: AsyncSession,
    appointment_id: str,
    patient_id: str,
) -> dict:
    """Cancel an existing appointment."""
    result = await db.execute(
        select(Appointment).where(
            and_(
                Appointment.id == appointment_id,
                Appointment.patient_id == patient_id,
            )
        )
    )
    appt = result.scalar_one_or_none()
    if not appt:
        return {"success": False, "message": "Appointment not found."}

    appt.status = AppointmentStatus.cancelled
    await db.commit()
    return {"success": True, "message": "Appointment cancelled successfully.", "appointment_id": appointment_id}


async def reschedule_appointment(
    db: AsyncSession,
    appointment_id: str,
    patient_id: str,
    new_date: date,
    new_time: time,
) -> dict:
    """Reschedule an existing appointment to a new slot."""
    result = await db.execute(
        select(Appointment).where(
            and_(
                Appointment.id == appointment_id,
                Appointment.patient_id == patient_id,
            )
        )
    )
    appt = result.scalar_one_or_none()
    if not appt:
        return {"success": False, "message": "Appointment not found."}

    # Conflict check on new slot
    conflict = await db.execute(
        select(Appointment).where(
            and_(
                Appointment.doctor_id == appt.doctor_id,
                Appointment.date == new_date,
                Appointment.time == new_time,
                Appointment.status == AppointmentStatus.scheduled,
            )
        )
    )
    if conflict.scalar_one_or_none():
        return {"success": False, "message": f"New slot {new_time} is already taken."}

    appt.date = new_date
    appt.time = new_time
    appt.status = AppointmentStatus.rescheduled
    await db.commit()

    return {
        "success": True,
        "message": "Appointment rescheduled.",
        "new_date": str(new_date),
        "new_time": str(new_time)[:5],
    }
