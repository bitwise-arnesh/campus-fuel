"""Shared state for Campus Fuel (SQLite).

Streamlit sessions do not share memory, so the live counter, windows, orders and
logs live in a small local SQLite file. Open the Student view in one browser
window and the Ops dashboard in another: both read and write the same rows.
"""
from __future__ import annotations

import json
import random
import sqlite3
import time
from contextlib import contextmanager
from typing import Any, Optional

from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS windows (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL DEFAULT 'food_drop',
    name TEXT NOT NULL,
    pickup_point TEXT NOT NULL,
    n_required INTEGER NOT NULL,
    reward REAL NOT NULL DEFAULT 0,
    sponsor_funded INTEGER NOT NULL DEFAULT 1,
    created_ts REAL NOT NULL,
    cutoff_ts REAL NOT NULL,
    confirm_minutes INTEGER NOT NULL DEFAULT 15,
    status TEXT NOT NULL DEFAULT 'open',
    unlocked_ts REAL
);
CREATE TABLE IF NOT EXISTS intents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    window_id INTEGER NOT NULL,
    student TEXT NOT NULL,
    simulated INTEGER NOT NULL DEFAULT 0,
    guests INTEGER NOT NULL DEFAULT 1,
    restaurant_id TEXT,
    restaurant_name TEXT,
    item_id TEXT,
    item_name TEXT,
    item_price REAL,
    created_ts REAL NOT NULL,
    state TEXT NOT NULL DEFAULT 'intent'
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    window_id INTEGER NOT NULL,
    intent_id INTEGER,
    student TEXT NOT NULL,
    simulated INTEGER NOT NULL DEFAULT 0,
    mcp_order_id TEXT,
    payment_method TEXT,
    amount REAL,
    status TEXT NOT NULL DEFAULT 'ready',
    otp TEXT,
    created_ts REAL NOT NULL,
    collected_ts REAL,
    mode TEXT
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts REAL NOT NULL,
    window_id INTEGER,
    actor TEXT,
    kind TEXT,
    detail TEXT
);
CREATE TABLE IF NOT EXISTS mcp_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts REAL NOT NULL,
    server TEXT,
    tool TEXT,
    args TEXT,
    ok INTEGER,
    ms INTEGER,
    mode TEXT,
    summary TEXT
);
"""

ACTIVE_STATES = ("intent", "confirmed", "ordered", "collected", "expired")


@contextmanager
def conn():
    c = sqlite3.connect(DB_PATH, timeout=15, check_same_thread=False)
    c.row_factory = sqlite3.Row
    try:
        c.execute("PRAGMA journal_mode=WAL")
    except sqlite3.DatabaseError:
        pass
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init() -> None:
    with conn() as c:
        c.executescript(SCHEMA)


def reset_all() -> None:
    with conn() as c:
        for t in ("windows", "intents", "orders", "events", "mcp_log"):
            c.execute(f"DELETE FROM {t}")
        c.execute("DELETE FROM sqlite_sequence")


def _rows(cur) -> list[dict]:
    return [dict(r) for r in cur.fetchall()]


# ---------------------------------------------------------------- logging
def log_event(window_id: Optional[int], actor: str, kind: str, detail: str = "") -> None:
    with conn() as c:
        c.execute(
            "INSERT INTO events(ts, window_id, actor, kind, detail) VALUES(?,?,?,?,?)",
            (time.time(), window_id, actor, kind, detail),
        )


def list_events(window_id: Optional[int] = None, limit: int = 50) -> list[dict]:
    with conn() as c:
        if window_id is None:
            cur = c.execute("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,))
        else:
            cur = c.execute(
                "SELECT * FROM events WHERE window_id=? ORDER BY id DESC LIMIT ?",
                (window_id, limit),
            )
        return _rows(cur)


def _short(args: Any) -> str:
    try:
        text = json.dumps(args, ensure_ascii=False, default=str)
    except Exception:
        text = str(args)
    return text if len(text) <= 160 else text[:157] + "..."


def log_mcp(server: str, tool: str, args: Any, ok: bool, ms: int, mode: str, summary: str = "") -> None:
    with conn() as c:
        c.execute(
            "INSERT INTO mcp_log(ts, server, tool, args, ok, ms, mode, summary) VALUES(?,?,?,?,?,?,?,?)",
            (time.time(), server, tool, _short(args), 1 if ok else 0, ms, mode, summary[:300]),
        )


def list_mcp_log(limit: int = 30) -> list[dict]:
    with conn() as c:
        return _rows(c.execute("SELECT * FROM mcp_log ORDER BY id DESC LIMIT ?", (limit,)))


# ---------------------------------------------------------------- windows
def create_window(
    kind: str,
    name: str,
    pickup_point: str,
    n_required: int,
    reward: float,
    sponsor_funded: bool,
    cutoff_minutes: float,
    confirm_minutes: int,
) -> int:
    now = time.time()
    with conn() as c:
        cur = c.execute(
            "INSERT INTO windows(kind,name,pickup_point,n_required,reward,sponsor_funded,"
            "created_ts,cutoff_ts,confirm_minutes,status) VALUES(?,?,?,?,?,?,?,?,?,'open')",
            (kind, name, pickup_point, int(n_required), float(reward), 1 if sponsor_funded else 0,
             now, now + cutoff_minutes * 60, int(confirm_minutes)),
        )
        wid = cur.lastrowid
    log_event(wid, "ops", "window_created", f"{name} | N={n_required} | cutoff in {cutoff_minutes:g} min")
    return wid


def get_window(wid: int) -> Optional[dict]:
    with conn() as c:
        r = c.execute("SELECT * FROM windows WHERE id=?", (wid,)).fetchone()
    return dict(r) if r else None


def list_windows(kind: Optional[str] = None) -> list[dict]:
    with conn() as c:
        if kind:
            cur = c.execute("SELECT * FROM windows WHERE kind=? ORDER BY id DESC", (kind,))
        else:
            cur = c.execute("SELECT * FROM windows ORDER BY id DESC")
        return _rows(cur)


def count_intents(wid: int, simulated: Optional[bool] = None) -> int:
    q = "SELECT COALESCE(SUM(guests),0) AS n FROM intents WHERE window_id=? AND state != 'withdrawn'"
    p: list[Any] = [wid]
    if simulated is not None:
        q += " AND simulated=?"
        p.append(1 if simulated else 0)
    with conn() as c:
        return int(c.execute(q, p).fetchone()["n"])


def _set_status(wid: int, status: str, actor: str, detail: str = "") -> None:
    with conn() as c:
        if status == "unlocked":
            c.execute("UPDATE windows SET status=?, unlocked_ts=? WHERE id=?", (status, time.time(), wid))
        else:
            c.execute("UPDATE windows SET status=? WHERE id=?", (status, wid))
    log_event(wid, actor, f"status_{status}", detail)


def evaluate_window(wid: int) -> Optional[dict]:
    """Apply the unlock / missed / closed rules and return the fresh window row."""
    w = get_window(wid)
    if not w:
        return None
    now = time.time()
    n = count_intents(wid)
    if w["status"] == "open":
        if n >= w["n_required"]:
            _set_status(wid, "unlocked", "system", f"{n} of {w['n_required']} reached before cutoff")
        elif now > w["cutoff_ts"]:
            _set_status(wid, "missed", "system", f"cutoff passed with {n} of {w['n_required']}")
    elif w["status"] == "unlocked":
        if now > (w["unlocked_ts"] or now) + w["confirm_minutes"] * 60:
            _set_status(wid, "closed", "system", "confirmation window ended")
    return get_window(wid)


def pause_window(wid: int, reason: str) -> None:
    _set_status(wid, "paused", "ops", reason)


def resume_window(wid: int) -> None:
    w = get_window(wid)
    if not w:
        return
    new = "unlocked" if w["unlocked_ts"] else "open"
    _set_status(wid, new, "ops", "resumed")
    evaluate_window(wid)


def close_window(wid: int) -> None:
    _set_status(wid, "closed", "ops", "closed by ops")


def fast_forward_cutoff(wid: int) -> None:
    with conn() as c:
        c.execute("UPDATE windows SET cutoff_ts=? WHERE id=?", (time.time() - 1, wid))
    log_event(wid, "ops", "cutoff_fast_forward", "demo control: cutoff moved to now")
    evaluate_window(wid)


# ---------------------------------------------------------------- intents
def add_intent(
    wid: int,
    student: str,
    simulated: bool = False,
    guests: int = 1,
    restaurant_id: str = "",
    restaurant_name: str = "",
    item_id: str = "",
    item_name: str = "",
    item_price: float = 0.0,
) -> int:
    with conn() as c:
        cur = c.execute(
            "INSERT INTO intents(window_id,student,simulated,guests,restaurant_id,restaurant_name,"
            "item_id,item_name,item_price,created_ts,state) VALUES(?,?,?,?,?,?,?,?,?,?,'intent')",
            (wid, student, 1 if simulated else 0, int(guests), restaurant_id, restaurant_name,
             item_id, item_name, float(item_price), time.time()),
        )
        iid = cur.lastrowid
    if not simulated:
        log_event(wid, student, "intent_registered", f"{item_name or 'group table'} (no payment)")
    evaluate_window(wid)
    return iid


def find_intent(wid: int, student: str) -> Optional[dict]:
    with conn() as c:
        r = c.execute(
            "SELECT * FROM intents WHERE window_id=? AND student=? AND simulated=0 "
            "AND state != 'withdrawn' ORDER BY id DESC LIMIT 1",
            (wid, student),
        ).fetchone()
    return dict(r) if r else None


def withdraw_intent(intent_id: int, wid: int, student: str) -> None:
    with conn() as c:
        c.execute("UPDATE intents SET state='withdrawn' WHERE id=?", (intent_id,))
    log_event(wid, student, "intent_withdrawn", "")


def set_intent_state(intent_id: int, state: str) -> None:
    with conn() as c:
        c.execute("UPDATE intents SET state=? WHERE id=?", (state, intent_id))


def list_intents(wid: int) -> list[dict]:
    with conn() as c:
        return _rows(c.execute("SELECT * FROM intents WHERE window_id=? ORDER BY id", (wid,)))


# ---------------------------------------------------------------- orders
def _otp() -> str:
    return f"{random.randint(0, 9999):04d}"


def create_order(
    wid: int,
    intent_id: Optional[int],
    student: str,
    simulated: bool,
    mcp_order_id: str,
    payment_method: str,
    amount: float,
    mode: str,
) -> dict:
    otp = _otp()
    with conn() as c:
        cur = c.execute(
            "INSERT INTO orders(window_id,intent_id,student,simulated,mcp_order_id,payment_method,"
            "amount,status,otp,created_ts,mode) VALUES(?,?,?,?,?,?,?,'ready',?,?,?)",
            (wid, intent_id, student, 1 if simulated else 0, mcp_order_id, payment_method,
             float(amount), otp, time.time(), mode),
        )
        oid = cur.lastrowid
        if intent_id:
            c.execute("UPDATE intents SET state='ordered' WHERE id=?", (intent_id,))
    if not simulated:
        log_event(wid, student, "order_placed", f"{mcp_order_id} via {payment_method}, Rs {amount:g}")
    return get_order(oid)


def get_order(oid: int) -> Optional[dict]:
    with conn() as c:
        r = c.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    return dict(r) if r else None


def find_order(wid: int, student: str) -> Optional[dict]:
    with conn() as c:
        r = c.execute(
            "SELECT * FROM orders WHERE window_id=? AND student=? AND simulated=0 ORDER BY id DESC LIMIT 1",
            (wid, student),
        ).fetchone()
    return dict(r) if r else None


def list_orders(wid: int, status: Optional[str] = None) -> list[dict]:
    with conn() as c:
        if status:
            cur = c.execute(
                "SELECT * FROM orders WHERE window_id=? AND status=? ORDER BY id", (wid, status))
        else:
            cur = c.execute("SELECT * FROM orders WHERE window_id=? ORDER BY id", (wid,))
        return _rows(cur)


def verify_handover(wid: int, otp: str, order_id: Optional[int] = None) -> Optional[dict]:
    """Mark an order as collected if the OTP matches. Returns the order or None."""
    otp = (otp or "").strip()
    with conn() as c:
        if order_id:
            r = c.execute(
                "SELECT * FROM orders WHERE id=? AND window_id=? AND status='ready' AND otp=?",
                (order_id, wid, otp)).fetchone()
        else:
            r = c.execute(
                "SELECT * FROM orders WHERE window_id=? AND status='ready' AND otp=? ORDER BY id LIMIT 1",
                (wid, otp)).fetchone()
        if not r:
            return None
        c.execute("UPDATE orders SET status='collected', collected_ts=? WHERE id=?", (time.time(), r["id"]))
        if r["intent_id"]:
            c.execute("UPDATE intents SET state='collected' WHERE id=?", (r["intent_id"],))
    log_event(wid, "desk", "handover_verified", f"{r['student']} / {r['mcp_order_id']}")
    return get_order(r["id"])


# ---------------------------------------------------------------- simulation (clearly labelled)
def simulate_intents(wid: int, k: int, catalogue: list[dict]) -> int:
    """Add k SIMULATED students. They are flagged simulated=1 everywhere in the UI."""
    existing = len([i for i in list_intents(wid) if i["simulated"]])
    for j in range(k):
        pick = random.choice(catalogue) if catalogue else {}
        add_intent(
            wid,
            student=f"Simulated student {existing + j + 1:02d}",
            simulated=True,
            restaurant_id=pick.get("restaurant_id", ""),
            restaurant_name=pick.get("restaurant_name", ""),
            item_id=pick.get("item_id", ""),
            item_name=pick.get("item_name", ""),
            item_price=pick.get("price", 0),
        )
    log_event(wid, "ops", "simulated_students_added", f"+{k} simulated students (demo control)")
    return k


def simulate_orders(wid: int, conversion: float = 0.8) -> tuple[int, int]:
    """Turn a share of simulated intents into simulated orders; the rest expire."""
    pending = [i for i in list_intents(wid) if i["simulated"] and i["state"] == "intent"]
    keep = round(len(pending) * conversion)
    ordered = expired = 0
    for idx, it in enumerate(pending):
        if idx < keep:
            create_order(wid, it["id"], it["student"], True,
                         f"SIM-{random.randint(100000, 999999)}", "Simulated", it["item_price"] or 0, "demo")
            ordered += 1
        else:
            set_intent_state(it["id"], "expired")
            expired += 1
    log_event(wid, "ops", "simulated_confirmations", f"{ordered} simulated orders, {expired} expired")
    return ordered, expired


# ---------------------------------------------------------------- stats
def window_stats(wid: int) -> dict:
    w = get_window(wid) or {}
    intents = [i for i in list_intents(wid) if i["state"] != "withdrawn"]
    orders = list_orders(wid)
    collected = [o for o in orders if o["status"] == "collected"]
    waits = [(o["collected_ts"] - o["created_ts"]) / 60 for o in collected if o["collected_ts"]]
    ordered_n = len(orders)
    total = sum(i["guests"] for i in intents)
    return {
        "intents": total,
        "real": sum(i["guests"] for i in intents if not i["simulated"]),
        "simulated": sum(i["guests"] for i in intents if i["simulated"]),
        "orders": ordered_n,
        "collected": len(collected),
        "waiting": ordered_n - len(collected),
        "conversion": (ordered_n / len(intents)) if intents else 0.0,
        "avg_wait_min": (sum(waits) / len(waits)) if waits else None,
        "reward_cap": (w.get("reward", 0) or 0) * (w.get("n_required", 0) or 0),
        "reward_earned": (w.get("reward", 0) or 0) * len(orders) if w.get("status") in ("unlocked", "closed") else 0,
    }
