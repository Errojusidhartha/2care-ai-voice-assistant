import json
import redis.asyncio as aioredis
from typing import Any, Optional
from config.settings import get_settings

settings = get_settings()

_redis: Optional[aioredis.Redis] = None


async def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = await aioredis.from_url(settings.redis_url, decode_responses=True)
    return _redis


class MemoryManager:
    def __init__(self, redis: aioredis.Redis):
        self.redis = redis
        self.ttl = settings.session_ttl

    # ── Session memory (conversation context) ──────────────────────────────
    async def get_session(self, session_id: str) -> list[dict]:
        raw = await self.redis.get(f"session:{session_id}")
        return json.loads(raw) if raw else []

    async def append_session(self, session_id: str, role: str, content: str):
        history = await self.get_session(session_id)
        history.append({"role": role, "content": content})
        # Keep last 20 turns to avoid token bloat
        history = history[-20:]
        await self.redis.setex(f"session:{session_id}", self.ttl, json.dumps(history))

    async def clear_session(self, session_id: str):
        await self.redis.delete(f"session:{session_id}")

    # ── Persistent memory (user preferences / history) ─────────────────────
    async def get_patient_profile(self, patient_id: str) -> dict:
        raw = await self.redis.get(f"patient:{patient_id}")
        return json.loads(raw) if raw else {}

    async def update_patient_profile(self, patient_id: str, data: dict):
        existing = await self.get_patient_profile(patient_id)
        existing.update(data)
        await self.redis.set(f"patient:{patient_id}", json.dumps(existing))

    # ── Latency tracking ───────────────────────────────────────────────────
    async def log_latency(self, session_id: str, metrics: dict):
        await self.redis.lpush(f"latency:{session_id}", json.dumps(metrics))
        await self.redis.expire(f"latency:{session_id}", 86400)
