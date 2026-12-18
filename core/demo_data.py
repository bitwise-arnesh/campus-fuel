"""Clearly-labelled DEMO data used when the app runs in Demo mode.

None of this is Swiggy data. It exists so the whole journey can be shown
without a Swiggy account. Live mode never uses it.
"""
from __future__ import annotations

DEMO_ADDRESSES = [
    {"id": "demo-addr-gate", "label": "Campus gate desk (demo)", "line": "Main gate staffed desk, demo campus"},
    {"id": "demo-addr-hostel", "label": "Hostel block A (demo)", "line": "Hostel block A, demo campus"},
]

DEMO_RESTAURANTS = [
    {"id": "demo-r1", "name": "Demo Rolls and Wraps", "cuisines": "Rolls, Wraps", "rating": 4.2, "eta": "25 min", "status": "OPEN"},
    {"id": "demo-r2", "name": "Demo Biryani House", "cuisines": "Biryani, North Indian", "rating": 4.1, "eta": "30 min", "status": "OPEN"},
    {"id": "demo-r3", "name": "Demo Healthy Bowls", "cuisines": "Bowls, Salads", "rating": 4.4, "eta": "28 min", "status": "OPEN"},
]

DEMO_MENUS = {
    "demo-r1": [
        {"id": "demo-r1-i1", "name": "Egg roll", "price": 99.0, "veg": False},
        {"id": "demo-r1-i2", "name": "Paneer wrap", "price": 119.0, "veg": True},
        {"id": "demo-r1-i3", "name": "Chicken kathi roll", "price": 149.0, "veg": False},
    ],
    "demo-r2": [
        {"id": "demo-r2-i1", "name": "Veg biryani (regular)", "price": 129.0, "veg": True},
        {"id": "demo-r2-i2", "name": "Chicken biryani (regular)", "price": 169.0, "veg": False},
    ],
    "demo-r3": [
        {"id": "demo-r3-i1", "name": "Protein rice bowl", "price": 149.0, "veg": True},
        {"id": "demo-r3-i2", "name": "Grilled chicken salad", "price": 179.0, "veg": False},
    ],
}

# Used to give SIMULATED students something to "order".
SIM_CATALOGUE = [
    {"restaurant_id": r["id"], "restaurant_name": r["name"], "item_id": it["id"],
     "item_name": it["name"], "price": it["price"]}
    for r in DEMO_RESTAURANTS for it in DEMO_MENUS[r["id"]]
]

DEMO_PAYMENT_METHODS = [
    {"id": "demo-upi-qr", "label": "UPI scan QR (demo)", "kind": "upi_qr"},
    {"id": "Cash", "label": "Cash on delivery (demo)", "kind": "cash"},
]

DEMO_DINEOUT_RESTAURANTS = [
    {"id": "demo-d1", "name": "Demo Terrace Cafe", "cuisines": "Cafe, Continental", "rating": 4.3, "cost_for_two": "Rs 800"},
    {"id": "demo-d2", "name": "Demo Grill House", "cuisines": "Grill, North Indian", "rating": 4.0, "cost_for_two": "Rs 1,000"},
]

DEMO_SLOTS = [
    {"label": "Sat 7:30 pm", "reservation_time": "19:30", "slot_id": "demo-s1", "item_id": "demo-deal", "free": True},
    {"label": "Sat 8:30 pm", "reservation_time": "20:30", "slot_id": "demo-s2", "item_id": "demo-deal", "free": True},
    {"label": "Sun 1:00 pm", "reservation_time": "13:00", "slot_id": "demo-s3", "item_id": "demo-deal", "free": True},
]
