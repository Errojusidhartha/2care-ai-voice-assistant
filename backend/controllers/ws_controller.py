import json
import time
import uuid
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from database.connection import get_db
from memory.manager import MemoryManager, get_redis
from services.stt_service import transcribe_audio
from services.language_service import detect_language
from services.tts_service import synthesize_speech
from agent.llm_agent import run_agent
from agent.tools import (
    book_appointment,
    cancel_appointment,
    reschedule_appointment,
    check_availability,
)
from datetime import date, time as dtime
import logging

logger = logging.getLogger(__name__)
router = APIRouter(tags=["websocket"])


@router.websocket("/ws/audio")
async def audio_ws(websocket: WebSocket):
    await websocket.accept()
    session_id = str(uuid.uuid4())

    # ── Setup Redis memory (optional — graceful fallback) ──────────────────
    memory = None
    try:
        redis = await get_redis()
        memory = MemoryManager(redis)
    except Exception as e:
        logger.warning(f"Redis unavailable, running without memory: {e}")

    # ── Setup DB session ───────────────────────────────────────────────────
    db = None
    db_gen = None
    try:
        db_gen = get_db()
        db = await db_gen.__anext__()
    except Exception as e:
        logger.warning(f"DB unavailable, running without DB: {e}")

    await websocket.send_json({"type": "session", "session_id": session_id})

    try:
        while True:
            try:
                data = await websocket.receive()
            except (WebSocketDisconnect, RuntimeError):
                break

            if data.get("type") == "websocket.disconnect":
                break

            if "bytes" in data and data["bytes"]:
                audio_bytes = data["bytes"]
                pipeline_start = time.perf_counter()

                # 1. STT
                try:
                    stt_result = await transcribe_audio(audio_bytes)
                    transcript = stt_result["transcript"]
                except Exception as e:
                    logger.error(f"STT error: {e}")
                    await websocket.send_json({"type": "error", "message": "Speech recognition failed."})
                    continue

                if not transcript:
                    await websocket.send_json({"type": "error", "message": "Could not transcribe audio."})
                    continue

                await websocket.send_json({"type": "transcript", "text": transcript})

                # 2. Language detection
                language = detect_language(transcript)
                await websocket.send_json({"type": "language", "language": language})

                # 3. AI Agent
                try:
                    history = await memory.get_session(session_id) if memory else []
                    agent_result = await run_agent(transcript, history, language)
                    ai_response = agent_result.get("response", "I'm sorry, something went wrong.")
                except Exception as e:
                    logger.error(f"Agent error: {e}", exc_info=True)
                    ai_response = f"Agent error: {str(e)}"
                    agent_result = {"intent": "unknown", "response": ai_response}

                # 4. Tool execution
                tool_result = None
                if db:
                    try:
                        tool_result = await _execute_tool(agent_result, db)
                        if tool_result:
                            ai_response = _enrich_response(ai_response, tool_result)
                            await websocket.send_json({"type": "tool_result", "data": tool_result})
                    except Exception as e:
                        logger.error(f"Tool error: {e}")

                # 5. Update session memory
                if memory:
                    try:
                        await memory.append_session(session_id, "user", transcript)
                        await memory.append_session(session_id, "assistant", ai_response)
                    except Exception as e:
                        logger.warning(f"Memory update failed: {e}")

                # 6. TTS
                try:
                    tts_result = await synthesize_speech(ai_response, language)
                except Exception as e:
                    logger.error(f"TTS error: {e}")
                    tts_result = {"audio_base64": "", "format": "mp3", "tts_latency_ms": 0}

                # 7. Send final response
                total_ms = round((time.perf_counter() - pipeline_start) * 1000, 2)
                await websocket.send_json({
                    "type": "response",
                    "text": ai_response,
                    "audio_base64": tts_result["audio_base64"],
                    "audio_format": tts_result["format"],
                    "intent": agent_result.get("intent"),
                    "appointment": _extract_appointment(agent_result, tool_result),
                    "latency": {
                        "stt_ms": stt_result.get("stt_latency_ms", 0),
                        "agent_ms": agent_result.get("agent_latency_ms", 0),
                        "tts_ms": tts_result.get("tts_latency_ms", 0),
                        "total_ms": total_ms,
                    },
                })

            elif "text" in data and data["text"]:
                try:
                    msg = json.loads(data["text"])
                    if msg.get("type") == "set_patient" and memory:
                        await memory.update_patient_profile(
                            msg["patient_id"], {"name": msg.get("name", "")}
                        )
                        await websocket.send_json({"type": "ack", "message": "Patient profile set."})
                except Exception as e:
                    logger.error(f"Text message error: {e}")

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {session_id}")
        if memory:
            try:
                await memory.clear_session(session_id)
            except Exception:
                pass
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        if db_gen:
            try:
                await db_gen.aclose()
            except Exception:
                pass


async def _execute_tool(agent_result, db):
    intent = agent_result.get("intent")
    if intent == "check_availability":
        if agent_result.get("doctor") and agent_result.get("date"):
            return await check_availability(db, agent_result["doctor"], date.fromisoformat(agent_result["date"]))
    elif intent == "book":
        if all([agent_result.get("doctor"), agent_result.get("date"), agent_result.get("time")]):
            return await book_appointment(
                db,
                patient_id=agent_result.get("patient_id") or "guest",
                doctor_id=agent_result["doctor"].lower().replace(" ", "_"),
                doctor_name=agent_result["doctor"],
                appt_date=date.fromisoformat(agent_result["date"]),
                appt_time=dtime.fromisoformat(agent_result["time"]),
            )
    elif intent == "cancel":
        if agent_result.get("appointment_id") and agent_result.get("patient_id"):
            return await cancel_appointment(db, agent_result["appointment_id"], agent_result["patient_id"])
    elif intent == "reschedule":
        if all([agent_result.get("appointment_id"), agent_result.get("date"), agent_result.get("time")]):
            return await reschedule_appointment(
                db,
                agent_result["appointment_id"],
                agent_result.get("patient_id") or "guest",
                date.fromisoformat(agent_result["date"]),
                dtime.fromisoformat(agent_result["time"]),
            )
    return None


def _enrich_response(base_response, tool_result):
    if not tool_result.get("success", True):
        alts = tool_result.get("alternatives", [])
        if alts:
            return base_response + f" Available slots: {', '.join(alts)}."
    return base_response


def _extract_appointment(agent_result, tool_result):
    if tool_result and tool_result.get("success"):
        return tool_result
    if agent_result.get("doctor") and agent_result.get("date"):
        return {
            "doctor": agent_result.get("doctor"),
            "date": agent_result.get("date"),
            "time": agent_result.get("time"),
        }
    return None
