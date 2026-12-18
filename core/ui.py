"""Shared layout, theme and small components."""
from __future__ import annotations

import streamlit as st

import config
from core import auth, db, logic

FONT_IMPORT = "@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');"

CSS = FONT_IMPORT + """
html, body, [class*="css"], .stApp { font-family: 'Manrope', 'Segoe UI', system-ui, sans-serif; }
.block-container { padding-top: 2.2rem; max-width: 1180px; }
h1, h2, h3 { letter-spacing: -0.01em; }
.cf-title { font-size: 2.1rem; font-weight: 800; line-height: 1.15; margin: 0 0 .25rem 0; }
.cf-sub { color: #5B6270; font-size: 1.02rem; margin-bottom: 1.2rem; max-width: 62ch; }
.cf-counter { display:flex; align-items:baseline; gap:.5rem; font-variant-numeric: tabular-nums; }
.cf-counter .num { font-size: 4.2rem; font-weight: 800; line-height: 1; color:#171A21; }
.cf-counter .of { font-size: 1.6rem; font-weight: 600; color:#8A91A0; }
.cf-bar { height: 12px; background:#E8EAEE; border-radius: 99px; overflow:hidden; margin:.7rem 0 .4rem 0; }
.cf-bar > div { height:100%; background:#FC8019; border-radius: 99px; transition: width .4s ease; }
.cf-bar.done > div { background:#1F9D55; }
.cf-pill { display:inline-block; padding:.18rem .7rem; border-radius:99px; font-weight:700; font-size:.82rem; }
.cf-pill.open { background:#FFF1E3; color:#B45309; }
.cf-pill.unlocked { background:#DDF5E7; color:#146C3A; }
.cf-pill.missed, .cf-pill.paused { background:#FDE4E4; color:#A12626; }
.cf-pill.closed { background:#ECEEF2; color:#4B5260; }
.cf-pill.sim { background:#EDE7FB; color:#5B3DB5; }
.cf-pill.demo { background:#EDE7FB; color:#5B3DB5; }
.cf-pill.live { background:#DDF5E7; color:#146C3A; }
.cf-note { font-size:.86rem; color:#5B6270; }
.cf-otp { font-size: 3rem; font-weight: 800; letter-spacing: .25em; font-variant-numeric: tabular-nums; }
div[data-testid="stMetricValue"] { font-variant-numeric: tabular-nums; }
@media (prefers-reduced-motion: reduce) { .cf-bar > div { transition: none; } }
"""


def page_setup(title: str, icon: str = "🍽️") -> None:
    st.set_page_config(page_title=f"{title} | Campus Fuel", page_icon=icon, layout="wide",
                       initial_sidebar_state="expanded")
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
    db.init()
    _sidebar()


def _sidebar() -> None:
    sb = st.sidebar
    sb.markdown("### Campus Fuel")
    sb.caption("Pay students for certainty, not convenience.")
    options = {"Demo (simulated Swiggy MCP)": "demo", "Live (real Swiggy MCP)": "live"}
    labels = list(options)
    current = st.session_state.get("mode", config.DEFAULT_MODE if config.DEFAULT_MODE in ("demo", "live") else "demo")
    choice = sb.radio("Swiggy MCP mode", labels, index=0 if current == "demo" else 1, key="mode_choice")
    st.session_state["mode"] = options[choice]
    if st.session_state["mode"] == "live":
        s = auth.status()
        if s["connected"]:
            sb.success(f"Swiggy connected, token valid ~{int(s['expires_in'] // 3600)} h")
        else:
            sb.warning("Not connected. Open Home to sign in.")
        st.session_state["dry_run"] = sb.toggle(
            "Dry run: never place real orders or bookings", value=st.session_state.get("dry_run", True),
            key="dry_run_toggle", help="Leave this ON while testing. Turn it OFF only for the one real order in your video.")
    else:
        sb.caption("Demo mode shows simulated data. Nothing real is ordered.")
        st.session_state["dry_run"] = True


def hero(title: str, sub: str) -> None:
    st.markdown(f'<div class="cf-title">{title}</div><div class="cf-sub">{sub}</div>', unsafe_allow_html=True)


def pill(text: str, kind: str) -> str:
    return f'<span class="cf-pill {kind}">{text}</span>'


def mode_pill() -> str:
    m = st.session_state.get("mode", "demo")
    return pill("Live Swiggy MCP" if m == "live" else "Demo data", m)


def counter(joined: int, needed: int, status: str, sim: int = 0) -> None:
    pct = min(100, int(joined / needed * 100)) if needed else 0
    done = "done" if status in ("unlocked", "closed") or joined >= needed else ""
    st.markdown(
        f'<div class="cf-counter"><span class="num">{joined}</span><span class="of">of {needed} needed</span></div>'
        f'<div class="cf-bar {done}"><div style="width:{pct}%"></div></div>',
        unsafe_allow_html=True)
    if sim:
        st.markdown(f'<span class="cf-note">Includes {sim} simulated students (demo control)</span>', unsafe_allow_html=True)


STATUS_TEXT = {
    "open": "Collecting intents",
    "unlocked": "Unlocked: confirm and order",
    "missed": "Threshold not reached",
    "paused": "Paused by ops",
    "closed": "Closed",
}


def status_pill(status: str) -> str:
    return pill(STATUS_TEXT.get(status, status), status if status in STATUS_TEXT else "closed")


def live_fragment(seconds: int = 2):
    """Decorator: auto-refresh a section every few seconds (needs Streamlit >= 1.37)."""
    def deco(fn):
        if hasattr(st, "fragment"):
            return st.fragment(run_every=seconds)(fn)
        return fn
    return deco


def tool_log(limit: int = 12, key: str = "toollog") -> None:
    rows = db.list_mcp_log(limit)
    if not rows:
        st.caption("No MCP calls yet. They appear here as the journey runs.")
        return
    table = [{
        "Time": logic.fmt_clock(r["ts"]), "Server": r["server"], "Tool": r["tool"],
        "Arguments": r["args"], "ms": r["ms"], "OK": "yes" if r["ok"] else "no",
        "Mode": r["mode"],
    } for r in rows]
    show_table(table)


def need_live_connection() -> bool:
    """True if the live mode is selected but there is no token. Shows a helpful message."""
    if st.session_state.get("mode") == "live" and not auth.status()["connected"]:
        st.error("Live mode needs a Swiggy connection. Open Home and sign in first.")
        nav_link("Home.py", "Go to Home")
        return True
    return False


def show_table(rows) -> None:
    """st.dataframe that works across Streamlit versions."""
    try:
        st.dataframe(rows, width="stretch", hide_index=True)
    except TypeError:
        st.dataframe(rows, use_container_width=True, hide_index=True)


def nav_link(path: str, label: str, icon: str = "") -> None:
    """st.page_link that never crashes the page if navigation is unavailable."""
    try:
        st.page_link(path, label=label, icon=icon or None)
    except Exception:  # noqa: BLE001
        st.caption(f"Open **{label}** from the sidebar.")
