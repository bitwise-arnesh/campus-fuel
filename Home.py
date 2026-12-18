"""Campus Fuel: home, setup and the recording checklist."""
import streamlit as st

import config
from core import auth, db, ui

ui.page_setup("Home", "🍽️")

# Handle the OAuth redirect back from Swiggy (?code=...&state=...)
qp = st.query_params
if "code" in qp and "state" in qp:
    try:
        auth.finish_auth(qp["code"], qp["state"])
        st.query_params.clear()
        st.session_state["mode"] = "live"
        st.success("Swiggy account connected. You can switch to Live mode in the sidebar.")
    except Exception as e:  # noqa: BLE001
        st.query_params.clear()
        st.error(f"Could not finish sign-in: {e}")

ui.hero("Campus Fuel",
        "Students register intent for a pickup window. When enough join before the cutoff, the window unlocks "
        "and each student confirms and pays for their own Swiggy order. No payment is taken before unlock.")

a, b, c = st.columns(3)
with a:
    ui.nav_link("pages/1_Student_view.py", "Student view", "🎒")
    st.caption("Register intent, watch the counter, order, collect.")
with b:
    ui.nav_link("pages/2_Ops_dashboard.py", "Ops dashboard", "📊")
    st.caption("Open windows, control unlock, handle failures.")
with c:
    ui.nav_link("pages/3_Handover_desk.py", "Handover desk", "🧾")
    st.caption("Verify the QR or OTP at the staffed pickup point.")
d, e, f = st.columns(3)
with d:
    ui.nav_link("pages/4_Group_table.py", "Group table (Dineout)", "🍽️")
    st.caption("The same unlock idea for a weekend group table.")
with e:
    ui.nav_link("pages/5_Economics.py", "Economics model", "📈")
    st.caption("The deck's slide 4 model, with live sliders.")

st.divider()
st.subheader("Connect your Swiggy account (Live mode)")
s = auth.status()
left, right = st.columns([3, 2])
with left:
    st.markdown(
        f"Status: {ui.pill('Connected', 'live') if s['connected'] else ui.pill('Not connected', 'paused')}",
        unsafe_allow_html=True)
    st.caption(f"Callback address for sign-in: `{config.REDIRECT_URI}` "
               "(it must match the address in your browser bar).")
    if st.button("Sign in with Swiggy", type="primary"):
        try:
            url = auth.begin_auth()
            st.link_button("Continue to Swiggy sign-in", url)
            st.caption("Sign in with your phone number and the OTP Swiggy sends. You will return here automatically.")
        except Exception as ex:  # noqa: BLE001
            st.error(f"Could not start sign-in: {ex}")
    if s["connected"] and st.button("Disconnect"):
        auth.clear()
        st.rerun()
with right:
    with st.expander("Sign-in not working? Paste a token instead"):
        tok = st.text_input("Bearer access token", type="password")
        if st.button("Save token") and tok:
            auth.save_manual_token(tok)
            st.success("Token saved on this computer.")
            st.rerun()
        st.caption("The token stays in data/swiggy_auth.json on this machine. Never share or commit it.")

st.divider()
st.subheader("Recording checklist")
st.markdown("""
1. **Reset the demo data** below, then open the **Ops dashboard** in one browser window and the **Student view** in another.
2. Ops: create a window (for example N = 20, cutoff 30 minutes). Student: choose a restaurant and item, then **register intent**. Nothing is charged.
3. Ops: add **simulated students** until the counter reaches N. Say out loud in the video that these are simulated.
4. The window **unlocks**. Student: build the cart, review the payment options, approve, and place the order.
5. Show the **tool-call panel** (it lists every Swiggy MCP call), then the **handover pass**. Verify it on the Handover desk.
6. Show both failure paths: **fast-forward the cutoff** on a second window (threshold missed) and **pause** a window (restaurant closed).
7. Optional: the **Group table** page for the Dineout occasion, and the **Economics** page for the numbers.
""")
st.info("Live mode with **Dry run** switched on stops before any real order. For the one real order in your video, "
        "turn Dry run off, use a cheap item under Rs 1,000, and be ready to collect it. Swiggy MCP has no cancel tool.")

st.divider()
with st.expander("Reset demo data"):
    st.caption("Deletes windows, intents, orders and logs from this computer. It does not touch your Swiggy account.")
    if st.button("Reset everything"):
        db.reset_all()
        st.success("Reset done.")
