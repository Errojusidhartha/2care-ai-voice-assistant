import json
import time
from openai import AsyncOpenAI
from config.settings import get_settings

settings = get_settings()
client = AsyncOpenAI(api_key=settings.openai_api_key)

SYSTEM_PROMPT = """You are 2Care AI, a professional multilingual healthcare appointment assistant.
You help patients book, cancel, and reschedule doctor appointments.

RULES:
- Always respond in the SAME language the patient used.
- Be concise, warm, and professional.
- Extract appointment details accurately.
- If information is missing, ask for it politely.
- Never make up doctor names or time slots.

After understanding the user's intent, respond with a JSON block inside <json></json> tags:
{
  "intent": "book" | "cancel" | "reschedule" | "check_availability" | "greeting" | "unknown",
  "doctor": "<doctor name or null>",
  "date": "<YYYY-MM-DD or null>",
  "time": "<HH:MM or null>",
  "patient_id": "<patient id if mentioned or null>",
  "response": "<your natural language reply to the patient>"
}

Always include the <json></json> block even for greetings or unknown intents.
"""


async def run_agent(
    user_text: str,
    session_history: list[dict],
    language: str = "EN",
) -> dict:
    """Run the LLM agent. Returns parsed intent + natural response + latency."""
    t0 = time.perf_counter()

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(session_history[-10:])  # last 10 turns for context
    messages.append({"role": "user", "content": user_text})

    completion = await client.chat.completions.create(
        model=settings.openai_model,
        messages=messages,
        temperature=0.3,
        max_tokens=512,
    )

    raw = completion.choices[0].message.content or ""
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    parsed = _parse_agent_output(raw)
    parsed["agent_latency_ms"] = latency_ms
    return parsed


def _parse_agent_output(raw: str) -> dict:
    """Extract JSON block from LLM output."""
    try:
        start = raw.index("<json>") + 6
        end = raw.index("</json>")
        data = json.loads(raw[start:end].strip())
        return data
    except (ValueError, json.JSONDecodeError):
        # Fallback: try to parse entire response as JSON
        try:
            return json.loads(raw.strip())
        except json.JSONDecodeError:
            return {
                "intent": "unknown",
                "doctor": None,
                "date": None,
                "time": None,
                "patient_id": None,
                "response": raw.strip() or "I'm sorry, I didn't understand that. Could you please repeat?",
            }
