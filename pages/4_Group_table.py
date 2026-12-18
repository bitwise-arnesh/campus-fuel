"""Second occasion: the same unlock idea for a weekend group table on Dineout."""
import datetime as dt

import streamlit as st

from core import db, logic, ui
from core.mcp_client import MCPError, get_client

ui.page_setup("Group table", "🍽️")
ui.hero("Group table (Dineout)",
        "The same mechanic for a weekend occasion: enough friends register intent, then one student books a free table. "
        "One student books for the whole group.")

if ui.need_live_connection():
    st.stop()
mcp = get_client()
is_live = st.session_state.get("mode") == "live"
st.markdown(ui.mode_pill(), unsafe_allow_html=True)

with st.expander("Create a group-table window", expanded=not db.list_windows("dineout")):
    with st.form("new_table_window"):
        c = st.columns(3)
        name = c[0].text_input("Occasion", "Weekend birthday dinner")
        n_required = c[1].number_input("Guests needed to unlock", 2, 30, 6, step=1)
        cutoff = c[2].number_input("Cutoff in (minutes)", 1.0, 600.0, 30.0, step=5.0)
        if st.form_submit_button("Create", type="primary"):
            st.session_state["table_window"] = db.create_window(
                "dineout", name, "Restaurant table (Dineout)", int(n_required), 0.0, True, float(cutoff), 30)
            st.rerun()

windows = db.list_windows("dineout")
if not windows:
    st.info("Create a window to begin.")
    st.stop()
ids = [w["id"] for w in windows]
idx = ids.index(st.session_state["table_window"]) if st.session_state.get("table_window") in ids else 0
wid = st.selectbox("Occasion", ids, index=idx,
                   format_func=lambda i: next(f"#{w['id']} {w['name']} ({w['status']})" for w in windows if w["id"] == i))


@ui.live_fragment(2)
def counter_panel(wid: int):
    w = db.evaluate_window(wid)
    s = db.window_stats(wid)
    ui.counter(s["intents"], w["n_required"], w["status"], s["simulated"])
    st.markdown(ui.status_pill(w["status"]), unsafe_allow_html=True)


counter_panel(wid)
w = db.evaluate_window(wid)

c = st.columns(3)
who = c[0].text_input("Your name", "Friend 1")
guests = c[1].number_input("People you are bringing (including you)", 1, 10, 1)
if c[2].button("Register intent (no booking yet)", type="primary") and w["status"] == "open":
    db.add_intent(wid, who, guests=int(guests))
    st.rerun()
if st.button("Add 3 simulated friends"):
    db.simulate_intents(wid, 3, [])
    st.rerun()
st.caption("Simulated friends are labelled as simulated. Say so in your video.")

if w["status"] == "missed":
    st.error("Not enough guests before the cutoff. Nothing was booked.")
if w["status"] == "unlocked":
    st.success("Unlocked. One student now books the table for the group.")
    total = db.count_intents(wid)
    lat = st.number_input("Campus latitude", value=12.9716, format="%.4f", help="Replace with your campus coordinates.")
    lng = st.number_input("Campus longitude", value=77.5946, format="%.4f")
    query = st.text_input("Search", "cafe")
    try:
        if st.button("Find restaurants"):
            st.session_state["do_rest"] = mcp.dineout_search(lat, lng, query)
        res = st.session_state.get("do_rest")
        if res and res["restaurants"]:
            rid = st.selectbox("Restaurant", [r["id"] for r in res["restaurants"]],
                               format_func=lambda i: next(f"{r['name']} ({r['cuisines']})" for r in res["restaurants"] if r["id"] == i))
            date = st.date_input("Date", dt.date.today() + dt.timedelta(days=2))
            if st.button("Check free slots"):
                mcp.dineout_details(rid, res["lat"], res["lng"])
                st.session_state["do_slots"] = mcp.dineout_slots(rid, date.isoformat(), res["lat"], res["lng"])
            slots = st.session_state.get("do_slots") or []
            if slots:
                label = {s["slot_id"]: s["label"] for s in slots}
                sid = st.radio("Slot", list(label), format_func=lambda i: label[i])
                slot = next(s for s in slots if s["slot_id"] == sid)
                ok = st.checkbox(f"I approve booking a free table for {total} guests")
                dry = st.session_state.get("dry_run", True) and is_live
                if dry:
                    st.info("Dry run is on: no real booking will be made.")
                if st.button("Book table", type="primary", disabled=not ok):
                    if dry:
                        st.session_state["booking"] = {"order_id": "DRYRUN-BOOKING"}
                    else:
                        st.session_state["booking"] = mcp.dineout_book(rid, slot, total, res["lat"], res["lng"])
                    db.log_event(wid, who, "table_booked", str(st.session_state["booking"]["order_id"]))
            elif st.session_state.get("do_slots") == []:
                st.warning("No free slots found for that date. Try another date or restaurant.")
        booking = st.session_state.get("booking")
        if booking:
            st.success(f"Booking reference: {booking['order_id']}")
            if st.button("Check booking status"):
                st.info(mcp.dineout_status(booking["order_id"])["status"])
    except MCPError as e:
        st.error(str(e))

with st.expander("Swiggy MCP tool calls"):
    ui.tool_log(12)
