# 2Care AI – Real-Time Multilingual Voice Appointment Assistant

A production-ready AI voice assistant for healthcare appointment management supporting English, Hindi, and Tamil.

---

## Architecture

```
Audio → STT (Whisper) → Language Detection → AI Agent (GPT-4o) → Tool Execution → TTS (gTTS) → Audio
```

**Stack:**
- Frontend: React 18 + TypeScript + Tailwind CSS + Framer Motion
- Backend: FastAPI + WebSockets (async)
- AI: OpenAI GPT-4o-mini
- STT: faster-whisper (local)
- TTS: gTTS (multilingual)
- Memory: Redis (session + persistent)
- Database: PostgreSQL (appointments)
- Deployment: Docker Compose

---

## Project Structure

```
voice-ai-agent/
├── frontend/                  # React UI
│   ├── src/
│   │   ├── components/        # Header, MicButton, TranscriptPanel, etc.
│   │   ├── hooks/             # useVoiceAgent, useDarkMode
│   │   └── types/             # TypeScript interfaces
│   └── Dockerfile
├── backend/
│   ├── main.py                # FastAPI app entry
│   ├── config/settings.py     # Centralized config
│   ├── controllers/
│   │   ├── ws_controller.py   # WebSocket /ws/audio
│   │   └── appointment_controller.py
│   ├── agent/
│   │   ├── llm_agent.py       # GPT-4o agent + prompt engineering
│   │   └── tools.py           # book/cancel/reschedule/availability
│   ├── services/
│   │   ├── stt_service.py     # Whisper STT
│   │   ├── tts_service.py     # gTTS
│   │   └── language_service.py
│   ├── memory/manager.py      # Redis session + persistent memory
│   ├── database/
│   │   ├── models.py          # SQLAlchemy models
│   │   └── connection.py      # Async DB setup
│   ├── scheduler/reminder.py  # Outbound reminder scheduler
│   └── Dockerfile
└── docker-compose.yml
```

---

## Quick Start

### Option 1 – Docker (Recommended)

```bash
# 1. Clone and enter project
cd voice-ai-agent

# 2. Set your OpenAI key
cp .env.example .env
# Edit .env and add: OPENAI_API_KEY=sk-...

# 3. Start everything
docker compose up --build

# Frontend → http://localhost:3000
# Backend  → http://localhost:8000
# API Docs → http://localhost:8000/docs
```

### Option 2 – Local Development

**Backend:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

# Set environment variables
copy .env.example .env
# Edit .env with your keys

uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
# → http://localhost:3000
```

**Services (required):**
```bash
# Redis
docker run -d -p 6379:6379 redis:7-alpine

# PostgreSQL
docker run -d -p 5432:5432 \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=twocare_db \
  postgres:16-alpine
```

---

## REST API

| Method | Endpoint | Description |
|--------|----------|-------------|
| WS | `/ws/audio` | Real-time audio stream |
| POST | `/appointments/book` | Book appointment |
| POST | `/appointments/cancel` | Cancel appointment |
| POST | `/appointments/reschedule` | Reschedule appointment |
| GET | `/appointments/availability` | Check doctor availability |
| GET | `/health` | Health check |

---

## WebSocket Protocol

**Client → Server:** Send raw audio bytes (WebM format)

**Server → Client messages:**

| type | payload | description |
|------|---------|-------------|
| `session` | `session_id` | Connection established |
| `transcript` | `text` | STT result |
| `language` | `language` | Detected language (EN/HI/TA) |
| `response` | `text`, `audio_base64`, `latency`, `appointment` | Full AI response |
| `tool_result` | `data` | Appointment operation result |
| `error` | `message` | Error details |

---

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | required |
| `OPENAI_MODEL` | Model name | `gpt-4o-mini` |
| `DATABASE_URL` | PostgreSQL URL | see .env |
| `REDIS_URL` | Redis URL | `redis://localhost:6379/0` |
| `WHISPER_MODEL` | Whisper model size | `base` |
| `SESSION_TTL` | Session expiry (seconds) | `3600` |

---

## Features

- Real-time voice conversation via WebSocket
- Multilingual: English, Hindi, Tamil
- Appointment booking, cancellation, rescheduling
- Conflict detection with alternative slot suggestions
- Session memory (Redis) + persistent patient profiles
- Latency tracking (STT / Agent / TTS / Total)
- Dark/light mode UI
- Outbound reminder scheduler (daily cron)
- Docker-ready for horizontal scaling

---

## Latency Target

| Stage | Target |
|-------|--------|
| STT | < 150ms |
| Agent | < 200ms |
| TTS | < 80ms |
| **Total** | **< 450ms** |

---

## License

MIT
