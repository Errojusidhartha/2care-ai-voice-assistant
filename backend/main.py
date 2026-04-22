from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database.connection import init_db
from controllers.appointment_controller import router as appt_router
from controllers.ws_controller import router as ws_router
from scheduler.reminder import start_scheduler, stop_scheduler
import logging

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(
    title="2Care AI – Voice Appointment Assistant",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(appt_router)
app.include_router(ws_router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "2Care AI Backend"}
