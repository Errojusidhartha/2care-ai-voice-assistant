from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy import select, and_
from database.connection import AsyncSessionLocal
from database.models import Appointment, AppointmentStatus
from datetime import date, timedelta
import logging

logger = logging.getLogger(__name__)
scheduler = AsyncIOScheduler()


async def send_reminders():
    """Send reminders for appointments scheduled tomorrow."""
    tomorrow = date.today() + timedelta(days=1)
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Appointment).where(
                and_(
                    Appointment.date == tomorrow,
                    Appointment.status == AppointmentStatus.scheduled,
                )
            )
        )
        appointments = result.scalars().all()
        for appt in appointments:
            # In production: integrate SMS/email/push notification here
            logger.info(
                f"[REMINDER] Patient {appt.patient_id} has appointment with "
                f"Dr. {appt.doctor_name} on {appt.date} at {appt.time}"
            )


def start_scheduler():
    scheduler.add_job(send_reminders, IntervalTrigger(hours=24), id="daily_reminders", replace_existing=True)
    scheduler.start()
    logger.info("Reminder scheduler started.")


def stop_scheduler():
    scheduler.shutdown()
