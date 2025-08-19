from fastapi import FastAPI
from pydantic import BaseModel
from .db import save_turn, last_n_turns, get_history, lookup_order, get_product_info, get_policy
from .llm_client import first_pass_action, final_answer

app = FastAPI(title="Shop Chatbot")

class ChatIn(BaseModel):
    session_id: str
    user_text: str

@app.get("/health")
def health():
    return {"status":"ok"}

@app.get("/sessions/{session_id}/history")
def history(session_id: str):
    return {"history": get_history(session_id)}

@app.post("/chat")
async def chat(inp: ChatIn):
    save_turn(inp.session_id, "user", inp.user_text)

    mem = [{"role": row["role"], "content": row["content"]} for row in last_n_turns(inp.session_id, 3)]

    plan = await first_pass_action(mem, inp.user_text)
    tool_ctx = None

    if plan.get("action") == "lookup_order":
        order_id = (plan.get("args") or {}).get("order_id", "")
        tool_ctx = lookup_order(order_id)
        save_turn(inp.session_id, "tool", str(tool_ctx), meta={"tool":"lookup_order","args":{"order_id":order_id}})

    elif plan.get("action") == "get_product_info":
        name = (plan.get("args") or {}).get("name", "%")
        tool_ctx = get_product_info(name)
        save_turn(inp.session_id, "tool", str(tool_ctx), meta={"tool":"get_product_info","args":{"name":name}})

    elif plan.get("action") == "get_warranty_policy":
        tool_ctx = get_policy("warranty")
        save_turn(inp.session_id, "tool", str(tool_ctx), meta={"tool":"get_warranty_policy"})

    reply = await final_answer(mem, inp.user_text, tool_ctx)
    save_turn(inp.session_id, "assistant", reply)

    return {"reply": reply}
