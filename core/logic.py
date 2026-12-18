"""Pure helpers: handover codes, QR images and the pilot economics from the deck."""
from __future__ import annotations

import io
import time

import qrcode

from config import ASSUMPTIONS


# ---------------------------------------------------------------- handover
def qr_png(payload: str) -> bytes:
    img = qrcode.make(payload, box_size=8, border=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def handover_payload(window_id: int, order_id: int, otp: str) -> str:
    return f"CF|{window_id}|{order_id}|{otp}"


def parse_handover(text: str) -> tuple[int | None, str]:
    """Accept a scanned 'CF|window|order|otp' string or a bare 4-digit OTP."""
    text = (text or "").strip()
    if text.startswith("CF|"):
        parts = text.split("|")
        if len(parts) == 4 and parts[2].isdigit():
            return int(parts[2]), parts[3]
    return None, text


def fmt_clock(ts: float | None) -> str:
    return time.strftime("%H:%M:%S", time.localtime(ts)) if ts else "-"


def fmt_countdown(seconds: float) -> str:
    seconds = max(int(seconds), 0)
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


# ---------------------------------------------------------------- economics (slide 4 of the deck)
def contribution(basket: float, margin: float) -> float:
    return basket * margin


def margin_per_order(share: float, contrib: float, reward: float, other: float, sponsor_funded: bool) -> float:
    """Incremental share x contribution - reward (if Swiggy pays) - other variable cost."""
    return share * contrib - (0.0 if sponsor_funded else reward) - other


def grid(contrib: float, other: float, shares=(0.40, 0.55, 0.70, 0.85), rewards=(10, 20, 30)) -> list[dict]:
    rows = []
    for s in shares:
        row = {"Incremental share": f"{int(s * 100)}%"}
        for r in rewards:
            row[f"Rs {r} reward, Swiggy-funded"] = round(margin_per_order(s, contrib, r, other, False), 2)
        row["Sponsor-funded reward"] = round(margin_per_order(s, contrib, 0, other, True), 2)
        rows.append(row)
    return rows


def desk_breakeven(per_order_margin: float, desk_cost: float) -> float | None:
    return None if per_order_margin <= 0 else desk_cost / per_order_margin


def pilot_per_drop(paid_orders: int, per_order_margin: float, desk_cost: float = 0.0) -> float:
    return paid_orders * per_order_margin - desk_cost


def scale_scenario(campuses: int, drops_per_month: int, orders_per_drop: int, per_order_margin: float) -> float:
    return campuses * drops_per_month * orders_per_drop * 12 * per_order_margin


def defaults() -> dict:
    return dict(ASSUMPTIONS)
