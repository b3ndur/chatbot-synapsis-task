import httpx, os

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

SYSTEM_FINALIZER = """You are a helpful customer support assistant for a small online shop.
Write concise, friendly answers.
If tool_ctx is provided (JSON), summarize it in plain language."""

SYSTEM_PLANNER = """Given the last user message and short memory, decide if a tool is needed.
Respond ONLY with compact JSON:
{"action": "lookup_order" | "get_product_info" | "get_warranty_policy" | "none", "args": {...}}
"""

async def ollama_chat(messages):
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.post(
            f"{OLLAMA_URL}/api/chat",
            json={"model": "llama3.2:3b", "messages": messages, "stream": False},
        )
        r.raise_for_status()
        data = r.json()
        return data["message"]["content"]

async def first_pass_action(memory_msgs, user_text: str) -> dict:
    msgs = [{"role":"system","content":SYSTEM_PLANNER}]
    msgs += memory_msgs
    msgs.append({"role":"user","content":user_text})
    out = await ollama_chat(msgs)
    import json
    try:
        return json.loads(out)
    except Exception:
        return {"action":"none","args":{}}

async def final_answer(memory_msgs, user_text: str, tool_ctx: dict | None) -> str:
    msgs = [{"role":"system","content":SYSTEM_FINALIZER}]
    msgs += memory_msgs
    if tool_ctx:
        msgs.append({"role":"system","content":f"tool_ctx={tool_ctx}"})
    msgs.append({"role":"user","content":user_text})
    return await ollama_chat(msgs)
