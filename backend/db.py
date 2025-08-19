import json, sqlite3, pathlib
from typing import List, Dict, Any, Optional

DB_PATH = pathlib.Path(__file__).with_name("db.sqlite")

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=3000;")
    return conn

def save_turn(session_id: str, role: str, content: str, meta: Optional[Dict[str, Any]] = None):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO conversations (session_id, role, content, meta_json) VALUES (?,?,?,?)",
            (session_id, role, content, json.dumps(meta) if meta else None),
        )
        conn.commit()
    finally:
        conn.close()

def last_n_turns(session_id: str, n: int = 3) -> List[Dict[str, Any]]:
    conn = get_conn()
    try:
        cur = conn.execute(
            """
            SELECT role, content, meta_json, created_at
            FROM conversations
            WHERE session_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (session_id, n),
        )
        rows = cur.fetchall()
        return [dict(r) for r in rows][::-1]
    finally:
        conn.close()

def get_history(session_id: str) -> List[Dict[str, Any]]:
    conn = get_conn()
    try:
        cur = conn.execute(
            "SELECT role, content, meta_json, created_at FROM conversations WHERE session_id=? ORDER BY id ASC",
            (session_id,),
        )
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

def lookup_order(order_id: str) -> Dict[str, Any]:
    conn = get_conn()
    try:
        cur = conn.execute("SELECT order_id, status, eta FROM orders WHERE order_id=?", (order_id,))
        row = cur.fetchone()
        if row:
            return {"found": True, "order_id": row["order_id"], "status": row["status"], "eta": row["eta"]}
        return {"found": False, "message": "Order not found"}
    finally:
        conn.close()

def get_product_info(name: str) -> Dict[str, Any]:
    conn = get_conn()
    try:
        cur = conn.execute("SELECT name, features FROM products WHERE name LIKE ?", (name,))
        row = cur.fetchone()
        if row:
            return {"found": True, "name": row["name"], "features": row["features"]}
        return {"found": False, "message": "Product not found"}
    finally:
        conn.close()

def get_policy(key: str) -> Dict[str, Any]:
    conn = get_conn()
    try:
        cur = conn.execute("SELECT key, content FROM policies WHERE key=?", (key,))
        row = cur.fetchone()
        if row:
            return {"found": True, "key": row["key"], "content": row["content"]}
        return {"found": False, "message": "Policy not found"}
    finally:
        conn.close()