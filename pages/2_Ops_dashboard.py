"""Ops / warden dashboard: create windows, watch the counter, control unlock and failures."""
import time

import streamlit as st

import config
from core import db, demo_data, logic, ui

ui.page_setup("Ops dashboard", "📊")
ui.hero("Ops dashboard",
        "What the warden and Swiggy ops see: the live counter, the unlock rule, pause controls and the incident log.")

A = config.ASSUMPTIONS

with st.expander("Create a pickup window", expanded=not db.list_windows("food_drop")):
    with st.form("new_window"):
        c1, c2 = st.columns(2)
        name = c1.text_input("Window name", "Late-night drop 10:30 pm")
        pickup = c2.text_input("Staffed pickup point", "Main gate desk (warden-approved)")
        c3, c4, c5, c6 = st.columns(4)
        n_required = c3.number_input("Intents needed to unlock (N)", 2, 200, 20, step=1)
        reward = c4.number_input("Reward per eligible order (Rs)", 0.0, 100.0, float(A["reward"]), step=5.0)
        cutoff = c5.number_input("Cutoff in (minutes)", 1.0, 600.0, 30.0, step=5.0)
        confirm = c6.number_input("Confirmation window (minutes)", 2, 60, 15, step=1)
        sponsor = st.checkbox("Reward is sponsor-funded (restaurant or brand pays)", value=True)
        if st.form_submit_button("Create window", type="primary"):
            wid_new = db.create_window("food_drop", name, pickup, int(n_required), float(reward), sponsor, float(cutoff), int(confirm))
            st.session_state["ops_window"] = wid_new
            st.rerun()

windows = db.list_windows("food_drop")
if not windows:
    st.info("Create a window to begin.")
    st.stop()

ids = [w["id"] for w in windows]
default_idx = ids.index(st.session_state["ops_window"]) if st.session_state.get("ops_window") in ids else 0
wid = st.selectbox("Window", ids, index=default_idx,
                   format_func=lambda i: next(f"#{w['id']} {w['name']} ({w['status']})" for w in windows if w["id"] == i))
st.session_state["ops_window"] = wid
st.markdown(ui.mode_pill(), unsafe_allow_html=True)


@ui.live_fragment(2)
def live_panel(wid: int):
    w = db.evaluate_window(wid)
    s = db.window_stats(wid)
    c1, c2 = st.columns([3, 2])
    with c1:
        ui.counter(s["intents"], w["n_required"], w["status"], s["simulated"])
    with c2:
        st.markdown(ui.status_pill(w["status"]), unsafe_allow_html=True)
        if w["status"] == "open":
            st.markdown(f"Cutoff in **{logic.fmt_countdown(w['cutoff_ts'] - time.time())}**")
        elif w["status"] == "unlocked":
            left = (w["unlocked_ts"] or time.time()) + w["confirm_minutes"] * 60 - time.time()
            st.markdown(f"Confirmation closes in **{logic.fmt_countdown(left)}**")
    m = st.columns(5)
    m[0].metric("Real intents", s["real"])
    m[1].metric("Simulated", s["simulated"])
    m[2].metric("Orders placed", s["orders"])
    m[3].metric("Collected", s["collected"])
    m[4].metric("Intent to order", f"{s['conversion'] * 100:.0f}%")
    g = st.columns(3)
    g[0].metric("Waiting at the desk", s["waiting"])
    g[1].metric("Avg wait to collect", f"{s['avg_wait_min']:.1f} min" if s["avg_wait_min"] is not None else "-")
    g[2].metric("Reward pool cap", f"Rs {s['reward_cap']:g}",
                help="Reward x N. Sponsor-funded means Swiggy's cost is Rs 0; issuance needs Swiggy approval.")
    done = s["collected"] / s["orders"] if s["orders"] else 0
    st.caption(f"Pilot gate check: on-time handover target is 95% or more. Collected so far: {done * 100:.0f}% of placed orders.")


live_panel(wid)
w = db.get_window(wid)

st.subheader("Controls")
c = st.columns(4)
if c[0].button("Add 5 simulated students"):
    db.simulate_intents(wid, 5, demo_data.SIM_CATALOGUE)
    st.rerun()
if c[1].button("Fill to N (simulated)"):
    need = max(w["n_required"] - db.count_intents(wid), 0)
    db.simulate_intents(wid, need, demo_data.SIM_CATALOGUE)
    st.rerun()
if c[2].button("Simulate confirmations (80%)"):
    o, e = db.simulate_orders(wid, 0.8)
    st.toast(f"{o} simulated orders, {e} expired")
    st.rerun()
if c[3].button("Fast-forward cutoff"):
    db.fast_forward_cutoff(wid)
    st.rerun()
st.caption("Simulated students are labelled as simulated everywhere. Say so in your video.")

d = st.columns(4)
reason = d[0].text_input("Pause reason", "Restaurant closed")
if d[1].button("Pause window"):
    db.pause_window(wid, reason)
    st.rerun()
if d[2].button("Resume window"):
    db.resume_window(wid)
    st.rerun()
if d[3].button("Close window"):
    db.close_window(wid)
    st.rerun()

st.subheader("Incident log")
ic = st.columns([2, 3, 1])
kind = ic[0].selectbox("Type", ["Late handover", "Restaurant delay", "Rider wait", "Access issue", "Food safety", "Complaint"])
note = ic[1].text_input("Note", "")
if ic[2].button("Log incident"):
    db.log_event(wid, "ops", f"incident: {kind}", note)
    st.rerun()

t1, t2, t3 = st.tabs(["Timeline", "Intents and orders", "Swiggy MCP tool calls"])
with t1:
    events = db.list_events(wid, 40)
    ui.show_table([{"Time": logic.fmt_clock(e["ts"]), "Who": e["actor"], "Event": e["kind"], "Detail": e["detail"]}
                   for e in events])
with t2:
    intents = db.list_intents(wid)
    ui.show_table([{"Student": i["student"], "Simulated": "yes" if i["simulated"] else "no",
                    "Item": i["item_name"], "Restaurant": i["restaurant_name"], "State": i["state"]}
                   for i in intents])
    orders = db.list_orders(wid)
    if orders:
        st.markdown("**Orders**")
        ui.show_table([{"Student": o["student"], "Swiggy order": o["mcp_order_id"], "Payment": o["payment_method"],
                        "Rs": o["amount"], "Status": o["status"], "Mode": o["mode"]} for o in orders])
with t3:
    ui.tool_log(20)
