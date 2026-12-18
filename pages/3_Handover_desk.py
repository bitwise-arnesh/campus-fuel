"""Handover desk: verify the QR or OTP at the staffed pickup point."""
import streamlit as st

from core import db, logic, ui

ui.page_setup("Handover desk", "🧾")
ui.hero("Handover desk",
        "The staffed desk checks each student's code before handing over the order. Riders never enter the hostel.")

windows = db.list_windows("food_drop")
if not windows:
    st.info("No window yet. Create one on the Ops dashboard.")
    st.stop()

ids = [w["id"] for w in windows]
wid = st.selectbox("Window", ids, format_func=lambda i: next(f"#{w['id']} {w['name']} ({w['status']})" for w in windows if w["id"] == i))
w = db.get_window(wid)
st.caption(f"Pickup point: {w['pickup_point']}")

with st.form("verify", clear_on_submit=True):
    code = st.text_input("Scan result or 4-digit OTP", placeholder="1234 or CF|1|7|1234")
    ok = st.form_submit_button("Verify and hand over", type="primary")
if ok:
    order_id, otp = logic.parse_handover(code)
    rec = db.verify_handover(wid, otp, order_id)
    if rec:
        st.success(f"Handed over to {rec['student']} ({rec['mcp_order_id']}).")
    else:
        st.error("No waiting order matches that code in this window.")


@ui.live_fragment(3)
def queue(wid: int):
    s = db.window_stats(wid)
    a, b, c = st.columns(3)
    a.metric("Waiting", s["waiting"])
    b.metric("Collected", s["collected"])
    c.metric("Avg wait", f"{s['avg_wait_min']:.1f} min" if s["avg_wait_min"] is not None else "-")
    waiting = db.list_orders(wid, "ready")
    st.markdown("**Waiting orders**")
    if not waiting:
        st.caption("Nothing waiting.")
    else:
        ui.show_table([{"Order": o["id"], "Student": o["student"], "Swiggy order": o["mcp_order_id"],
                        "Placed": logic.fmt_clock(o["created_ts"]),
                        "Simulated": "yes" if o["simulated"] else "no"} for o in waiting])
        st.caption("The OTP is shown to the student only. For a demo, open the Student view to read it.")


queue(wid)

if st.button("Collect all simulated orders (demo)"):
    n = 0
    for o in db.list_orders(wid, "ready"):
        if o["simulated"] and db.verify_handover(wid, o["otp"], o["id"]):
            n += 1
    st.toast(f"{n} simulated orders collected")
    st.rerun()
