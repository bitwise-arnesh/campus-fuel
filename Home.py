
"""Campus Fuel: home and setup."""

import streamlit as st

import config
from core import auth, db, ui


# --------------------------------------------------
# Hide Streamlit default header and toolbar
# --------------------------------------------------

st.markdown(
    """
    <style>
        /* Hide the complete Streamlit toolbar */
        [data-testid="stToolbar"] {
            display: none !important;
            visibility: hidden !important;
            height: 0 !important;
            position: fixed !important;
        }

        /* Hide Streamlit header */
        [data-testid="stHeader"] {
            display: none !important;
            visibility: hidden !important;
            height: 0 !important;
        }

        /* Hide top-right action buttons */
        [data-testid="stAppDeployButton"] {
            display: none !important;
        }

        /* Hide Main Menu */
        #MainMenu {
            display: none !important;
        }

        /* Hide footer */
        footer {
            display: none !important;
        }

        /* Remove unnecessary top spacing */
        .stAppViewBlockContainer {
            padding-top: 2rem !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# Page setup
# --------------------------------------------------

ui.page_setup("Home", "🍽️")


# --------------------------------------------------
# Handle Swiggy OAuth redirect
# --------------------------------------------------

qp = st.query_params

if "code" in qp and "state" in qp:
    try:
        auth.finish_auth(qp["code"], qp["state"])
        st.query_params.clear()
        st.session_state["mode"] = "live"

        st.success(
            "Swiggy account connected. "
            "You can switch to Live mode in the sidebar."
        )

    except Exception as e:
        st.query_params.clear()
        st.error(f"Could not finish sign-in: {e}")


# --------------------------------------------------
# Hero section
# --------------------------------------------------

ui.hero(
    "Campus Fuel",
    "Students register intent for a pickup window. "
    "When enough join before the cutoff, the window unlocks "
    "and each student confirms and pays for their own Swiggy order. "
    "No payment is taken before unlock."
)


# --------------------------------------------------
# Application navigation
# --------------------------------------------------

a, b, c = st.columns(3)

with a:
    ui.nav_link(
        "pages/1_Student_view.py",
        "Student view",
        "🎒"
    )
    st.caption(
        "Register intent, watch the counter, order, collect."
    )

with b:
    ui.nav_link(
        "pages/2_Ops_dashboard.py",
        "Ops dashboard",
        "📊"
    )
    st.caption(
        "Open windows, control unlock, handle failures."
    )

with c:
    ui.nav_link(
        "pages/3_Handover_desk.py",
        "Handover desk",
        "🧾"
    )
    st.caption(
        "Verify the QR or OTP at the staffed pickup point."
    )


d, e, f = st.columns(3)

with d:
    ui.nav_link(
        "pages/4_Group_table.py",
        "Group table (Dineout)",
        "🍽️"
    )
    st.caption(
        "The same unlock idea for a weekend group table."
    )

with e:
    ui.nav_link(
        "pages/5_Economics.py",
        "Economics model",
        "📈"
    )
    st.caption(
        "The deck's slide 4 model, with live sliders."
    )


# --------------------------------------------------
# Swiggy authentication
# --------------------------------------------------

st.divider()

st.subheader(
    "Connect your Swiggy account (Live mode)"
)

s = auth.status()

left, right = st.columns([3, 2])

with left:

    st.markdown(
        f"Status: "
        f"{ui.pill('Connected', 'live') if s['connected'] else ui.pill('Not connected', 'paused')}",
        unsafe_allow_html=True
    )

    st.caption(
        f"Callback address for sign-in: `{config.REDIRECT_URI}` "
        "(it must match the address in your browser bar)."
    )

    if st.button(
        "Sign in with Swiggy",
        type="primary"
    ):
        try:
            url = auth.begin_auth()

            st.link_button(
                "Continue to Swiggy sign-in",
                url
            )

            st.caption(
                "Sign in with your phone number and the OTP "
                "Swiggy sends. You will return here automatically."
            )

        except Exception as ex:
            st.error(
                f"Could not start sign-in: {ex}"
            )

    if s["connected"] and st.button("Disconnect"):
        auth.clear()
        st.rerun()


with right:

    with st.expander(
        "Sign-in not working? Paste a token instead"
    ):

        tok = st.text_input(
            "Bearer access token",
            type="password"
        )

        if st.button("Save token") and tok:
            auth.save_manual_token(tok)

            st.success(
                "Token saved on this computer."
            )

            st.rerun()

        st.caption(
            "The token stays in data/swiggy_auth.json "
            "on this machine. Never share or commit it."
        )


# --------------------------------------------------
# Demo data reset
# --------------------------------------------------

st.divider()

with st.expander("Reset demo data"):

    st.caption(
        "Deletes windows, intents, orders and logs "
        "from this computer. It does not touch your Swiggy account."
    )

    if st.button("Reset everything"):
        db.reset_all()
        st.success("Reset done.")
