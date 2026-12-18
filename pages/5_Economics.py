"""The deck's slide 4 model with live sliders. Assumptions, not Swiggy data."""
import streamlit as st

import config
from core import logic, ui

ui.page_setup("Economics", "📈")
ui.hero("Economics model",
        "Per-order margin = incremental share x contribution - reward (if Swiggy pays) - other variable cost. "
        "All inputs are planning assumptions to be replaced with pilot data.")
A = config.ASSUMPTIONS

with st.sidebar:
    st.markdown("### Model inputs")
    basket = st.slider("Student basket (Rs)", 100, 700, int(A["basket"]), 10)
    margin = st.slider("Contribution margin proxy (% of order value)", 3.0, 12.0, A["margin"] * 100, 0.1) / 100
    other = st.slider("Other variable cost per order (Rs)", 0, 30, int(A["other_cost"]), 1)
    reward = st.slider("Reward per eligible order (Rs)", 0, 40, int(A["reward"]), 5)
    share = st.slider("Incremental share of orders (%)", 10, 100, 55, 5) / 100
    sponsor = st.toggle("Sponsor funds the reward", value=True)
    desk = st.slider("Desk cost per drop (Rs)", 0, 1500, 0, 100,
                     help="0 means the campus provides the desk (security staff or volunteers).")

contrib = logic.contribution(basket, margin)
per_order = logic.margin_per_order(share, contrib, reward, other, sponsor)

a, b, c = st.columns(3)
a.metric("Contribution per order", f"Rs {contrib:.2f}")
b.metric("Margin per paid order", f"Rs {per_order:.2f}")
be = logic.desk_breakeven(per_order, desk) if desk else 0
c.metric("Orders per drop to cover desk", "n/a (margin <= 0)" if be is None else f"{be:.0f}")

st.subheader("Sensitivity at this basket")
st.caption("Rows are the incremental share of orders. Columns are who pays the reward.")
ui.show_table(logic.grid(contrib, other))

st.subheader("Pilot: paid orders per drop")
rows = []
for n in (20, 30, 40, 60):
    paid = round(n * 0.8)
    per_drop = logic.pilot_per_drop(paid, per_order, desk)
    rows.append({"N (intents needed)": n, "Paid orders at 80% conversion": paid,
                 "Contribution per drop (Rs)": round(per_drop, 0),
                 "Across 8 drops (Rs)": round(per_drop * 8, 0),
                 "After Rs %s setup (Rs)" % f"{A['setup_cost']:,.0f}": round(per_drop * 8 - A["setup_cost"], 0)})
ui.show_table(rows)
st.caption("The 80% intent-to-paid conversion is an assumption. The pilot measures the real figure, "
           "counting only students who said 'definitely'.")

st.subheader("Scale scenario")
cc = st.columns(3)
campuses = cc[0].number_input("Campuses", 1, 2000, 100)
drops = cc[1].number_input("Drops per campus per month", 1, 30, 8)
orders = cc[2].number_input("Paid orders per drop", 5, 200, 40)
annual = logic.scale_scenario(int(campuses), int(drops), int(orders), per_order)
st.metric("Annual contribution", f"Rs {annual / 100000:.1f} lakh",
          help="Before shared operating overhead. Campus operations must cost less than this divided by campus-months.")
if annual > 0 and campuses:
    st.caption(f"That is about Rs {annual / campuses / 12:,.0f} per campus per month. Campus operating cost must stay below this.")
else:
    st.caption("At these inputs the margin is not positive, so scaling adds no contribution. Try a sponsor-funded reward.")
