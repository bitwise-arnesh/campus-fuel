"""Student view: register intent, watch the counter, confirm and order, collect."""
import time

import streamlit as st

from core import db, logic, ui
from core.mcp_client import MCPError, cap_check, get_client

ui.page_setup("Student view", "🎒")
ui.hero("Student view",
        "Save your intent for a pickup window. You pay only after the window unlocks, and only for your own order.")

if ui.need_live_connection():
    st.stop()
mcp = get_client()
is_live = st.session_state.get("mode") == "live"

windows = db.list_windows("food_drop")
if not windows:
    st.info("No pickup window is open yet. Ops creates one first.")
    ui.nav_link("pages/2_Ops_dashboard.py", "Open the Ops dashboard", "📊")
    st.stop()

top = st.columns([2, 2, 1])
with top[0]:
    wid = st.selectbox("Pickup window", [w["id"] for w in windows],
                       format_func=lambda i: next(f"{w['name']} ({w['pickup_point']})" for w in windows if w["id"] == i))
with top[1]:
    student = st.text_input("Your name", value=st.session_state.get("student", "Student 1"), key="student_input")
    st.session_state["student"] = student.strip() or "Student 1"
student = st.session_state["student"]
with top[2]:
    st.markdown(ui.mode_pill(), unsafe_allow_html=True)


@ui.live_fragment(2)
def status_panel(wid: int):
    w = db.evaluate_window(wid)
    stats = db.window_stats(wid)
    changed = st.session_state.get(f"last_status_{wid}") != w["status"]
    st.session_state[f"last_status_{wid}"] = w["status"]
    c1, c2 = st.columns([3, 2])
    with c1:
        ui.counter(stats["intents"], w["n_required"], w["status"], stats["simulated"])
    with c2:
        st.markdown(ui.status_pill(w["status"]), unsafe_allow_html=True)
        if w["status"] == "open":
            st.markdown(f"Cutoff in **{logic.fmt_countdown(w['cutoff_ts'] - time.time())}**")
        elif w["status"] == "unlocked":
            left = (w["unlocked_ts"] or time.time()) + w["confirm_minutes"] * 60 - time.time()
            st.markdown(f"Confirmation window closes in **{logic.fmt_countdown(left)}**")
        reward = f"Rs {w['reward']:g} reward for each eligible completed order"
        reward += " (sponsor-funded; issuance needs Swiggy approval)" if w["sponsor_funded"] else " (issuance needs Swiggy approval)"
        st.caption(reward)
    if changed and st.session_state.get(f"seen_{wid}"):
        st.rerun()
    st.session_state[f"seen_{wid}"] = True


status_panel(wid)
w = db.evaluate_window(wid)
intent = db.find_intent(wid, student)
order = db.find_order(wid, student)
st.divider()

# ------------------------------------------------------------------ states without an order
if order:
    pass  # handled below
elif w["status"] == "missed":
    st.error("The threshold was not reached before the cutoff. No special drop and no reward. "
             "You can still order normally on Swiggy; this window will not charge you anything.")
    st.stop()
elif w["status"] == "paused":
    st.warning("Ops paused this window (for example the restaurant closed). Nothing was charged. "
               "Pick another window or wait for ops to resume.")
    st.stop()
elif w["status"] == "closed" and not intent:
    st.info("This window is closed.")
    st.stop()
elif w["status"] == "closed" and intent:
    st.info("The confirmation window ended before an order was placed. Nothing was charged.")
    st.stop()

# ------------------------------------------------------------------ step 1: register intent
if not intent and not order and w["status"] == "open":
    st.subheader("1. Choose your meal and register intent")
    st.caption("No payment and no order yet. This only saves what you plan to order.")
    try:
        if "addr" not in st.session_state or st.session_state.get("addr_mode") != st.session_state["mode"]:
            st.session_state["addr"] = mcp.addresses()
            st.session_state["addr_mode"] = st.session_state["mode"]
        addr = st.session_state["addr"]
        if not addr["addresses"]:
            st.error("This Swiggy account has no saved address. Save your campus pickup point in the Swiggy app first.")
            st.stop()
        ids = [a["id"] for a in addr["addresses"]]
        default = ids.index(addr["default_id"]) if addr.get("default_id") in ids else 0
        address_id = st.selectbox("Delivery address (use the staffed pickup point)", ids, index=default,
                                  format_func=lambda i: next(f"{a['label']}: {a['line']}" for a in addr["addresses"] if a["id"] == i))
        st.session_state["address_id"] = address_id
        q1, q2 = st.columns([3, 1])
        query = q1.text_input("Search restaurants", value="meal" if not is_live else "rolls")
        if q2.button("Search", type="primary") or "rest_results" not in st.session_state:
            st.session_state["rest_results"] = mcp.search_restaurants(address_id, query)
        rests = [r for r in st.session_state.get("rest_results", []) if r.get("status", "OPEN") in ("OPEN", "")]
        if not rests:
            st.warning("No open restaurants match. Try another search.")
            st.stop()
        rid = st.selectbox("Restaurant", [r["id"] for r in rests],
                           format_func=lambda i: next(f"{r['name']} ({r.get('cuisines', '')})" for r in rests if r["id"] == i))
        rest = next(r for r in rests if r["id"] == rid)
        cache = st.session_state.setdefault("menu_cache", {})
        mkey = f"{st.session_state['mode']}:{rid}"
        if mkey not in cache:
            cache[mkey] = mcp.menu(address_id, rid)
        items = [i for i in cache[mkey] if i["in_stock"]]
        simple = [i for i in items if not i["has_variants"] and not i["has_addons"]]
        if not simple:
            st.warning("This restaurant's items all need variants or add-ons, which this prototype does not handle. Pick another.")
            st.stop()
        iid = st.selectbox("Item", [i["id"] for i in simple],
                           format_func=lambda i: next(f"{x['name']}  Rs {x['price']:g}" for x in simple if x["id"] == i))
        item = next(x for x in simple if x["id"] == iid)
        if st.button("Register intent (no payment)", type="primary"):
            db.add_intent(wid, student, restaurant_id=rid, restaurant_name=rest["name"],
                          item_id=iid, item_name=item["name"], item_price=item["price"])
            st.session_state["pending_pick"] = {"address_id": address_id, "rest": rest, "item": item}
            st.rerun()
    except MCPError as e:
        st.error(str(e))
        st.stop()

# ------------------------------------------------------------------ waiting
if intent and not order and w["status"] == "open":
    st.success(f"Intent saved: {intent['item_name']} from {intent['restaurant_name']}. Nothing has been charged.")
    st.caption("Keep this page open. When the counter reaches the number needed, the window unlocks.")
    if st.button("Withdraw my intent"):
        db.withdraw_intent(intent["id"], wid, student)
        st.rerun()

# ------------------------------------------------------------------ step 2: confirm and order
if intent and not order and w["status"] == "unlocked":
    st.subheader("2. The window unlocked: confirm and order")
    pick = st.session_state.get("pending_pick") or {}
    address_id = pick.get("address_id") or st.session_state.get("address_id")
    if not address_id:
        addr = mcp.addresses()
        address_id = addr.get("default_id") or addr["addresses"][0]["id"]
        st.session_state["address_id"] = address_id
    st.write(f"**{intent['item_name']}** from **{intent['restaurant_name']}**")
    try:
        if st.button("Build my cart"):
            mcp.update_cart(address_id, intent["restaurant_id"], intent["restaurant_name"], intent["item_id"], 1)
            st.session_state["cart"] = mcp.cart(address_id, intent["restaurant_name"])
            st.session_state["pay_opts"] = mcp.payment_options(address_id)
        cart = st.session_state.get("cart")
        if cart:
            amount = cart["to_pay"]
            st.metric("Total to pay", f"Rs {amount:g}" if amount is not None else "see Swiggy cart")
            problem = cap_check(amount)
            if problem:
                st.error(problem)
            opts = st.session_state.get("pay_opts", {}).get("methods", [])
            if not opts:
                st.warning("Swiggy returned no payment options for this cart.")
            else:
                labels = {m["id"]: m["label"] for m in opts}
                pick_id = st.radio("Payment method", list(labels), format_func=lambda i: labels[i])
                method = next(m for m in opts if m["id"] == pick_id)
                approve = st.checkbox("I approve this order and payment")
                dry = st.session_state.get("dry_run", True) and is_live
                if is_live and dry:
                    st.info("Dry run is on: no real Swiggy order will be placed. The handover step still works with a test order id.")
                if is_live and not dry:
                    st.warning("Dry run is OFF. This places a REAL Swiggy order. There is no cancel tool.")
                if st.button("Place order", type="primary", disabled=not approve or bool(problem)):
                    if dry:
                        placed = {"order_id": f"DRYRUN-{int(time.time()) % 100000}", "bridge_url": None,
                                  "is_cash": True, "raw": {"note": "dry run, nothing sent"}}
                    else:
                        placed = mcp.place_order(address_id, method)
                    st.session_state["placed"] = placed
                    rec = db.create_order(wid, intent["id"], student, False, str(placed["order_id"]),
                                          method["label"], amount or 0, st.session_state["mode"])
                    st.rerun()
    except MCPError as e:
        st.error(str(e))
    st.caption("Cart cap for this prototype is Rs 1,000 (Swiggy Builders Club v1). One restaurant per cart.")

# ------------------------------------------------------------------ step 3: handover
if order:
    st.subheader("3. Pick up your order")
    placed = st.session_state.get("placed") or {}
    if placed.get("bridge_url") and order["status"] == "ready" and st.session_state.get("mode") == "live":
        st.info("UPI payment is pending. Open the link to pay, then check the status.")
        st.link_button("Pay with UPI", placed["bridge_url"])
        if st.button("I have paid: check status"):
            try:
                s = mcp.payment_status(placed)
                st.write(f"Payment status: **{s['status']}**")
                if s["status"] in ("success", "paid") and not s["confirmed"]:
                    mcp.confirm(placed)
                    st.success("Order confirmed.")
            except MCPError as e:
                st.error(str(e))
    cols = st.columns([1, 2])
    with cols[0]:
        st.image(logic.qr_png(logic.handover_payload(wid, order["id"], order["otp"])), width=220)
    with cols[1]:
        st.markdown("Your handover code")
        st.markdown(f'<div class="cf-otp">{order["otp"]}</div>', unsafe_allow_html=True)
        st.write(f"Show this at **{w['pickup_point']}**. Status: **{order['status']}**.")
        st.caption(f"Swiggy order id: {order['mcp_order_id']} ({order['mode']} mode)")
        if order["mcp_order_id"].startswith("DRYRUN"):
            st.caption("This is a dry-run order id. No real Swiggy order exists.")
    if st.button("Track my Swiggy order"):
        try:
            t = mcp.track(order["mcp_order_id"])
            st.info(f"{t['status']}. {t['eta']}")
        except MCPError as e:
            st.error(str(e))
    if order["status"] == "collected":
        st.success(f"Collected. You earned a Rs {w['reward']:g} reward, subject to Swiggy approval.")
