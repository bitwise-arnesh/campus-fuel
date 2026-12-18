# Campus Fuel prototype (Streamlit)

Working prototype for the Swiggy Food for Thought 2.0 submission.
Students register **intent** for a campus pickup window. When enough join before the cutoff, the
window **unlocks**; each student then confirms and pays for their own Swiggy order. No payment is
taken before unlock. Orders are collected at a staffed pickup desk with a QR or OTP.

## Quick start

Python 3.10 or newer.

- Windows: double-click `run.bat`
- Mac / Linux: `./run.sh`

Or by hand:

```
python -m venv .venv
.venv\Scripts\activate        # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run Home.py
```

Open http://localhost:8501. The app starts in **Demo mode** (simulated Swiggy responses), so you can
run the whole journey immediately.

## Pages

| Page | What it shows |
|---|---|
| Home | Connect Swiggy, recording checklist, reset |
| Student view | Intent, live counter, cart, payment, handover QR/OTP |
| Ops dashboard | Create windows, live counter, pause, fast-forward cutoff, incident log, MCP tool-call log |
| Handover desk | Verify QR or OTP, collection queue, average wait |
| Group table | Same unlock mechanic for a Dineout table booking |
| Economics | Slide 4 model with sliders (assumptions, not Swiggy data) |

Open **Student view** and **Ops dashboard** in two browser windows side by side. They share state
through a local SQLite file (`data/campus_fuel.db`), so the counter updates live.

## Live mode (real Swiggy MCP)

1. In the Swiggy app, save your **campus pickup point** as an address (for example "Main gate desk").
   The student flow delivers to a saved address.
2. Open **Home**, click **Sign in with Swiggy**, sign in with your phone number and OTP. The app uses
   OAuth 2.1 with PKCE and dynamic client registration, as in Swiggy's Builders Club docs.
3. In the sidebar switch to **Live (real Swiggy MCP)**.
4. Leave **Dry run** ON while testing. Dry run calls every read tool for real (addresses, search, menu,
   cart, payment options) but never calls `place_food_order` or `book_table`.
5. For the one real order in your video: turn Dry run off, pick a cheap item, keep the cart under
   Rs 1,000, and be ready to collect it. **Swiggy MCP has no cancel tool.**

Tools used (Food): `get_addresses`, `search_restaurants`, `get_restaurant_menu`, `update_food_cart`,
`get_food_cart`, `get_payment_options`, `place_food_order`, `check_payment_status`, `confirm_order`,
`track_food_order`. Dineout: `search_restaurants_dineout`, `get_restaurant_details`,
`get_available_slots`, `book_table`, `get_booking_status`.

### If sign-in fails

- The callback address must match your browser address exactly. Default is `http://localhost:8501/`.
  If you use another port, set `CAMPUS_FUEL_APP_URL`, for example `set CAMPUS_FUEL_APP_URL=http://localhost:8502`.
- Swiggy allows `http://localhost` redirects for development. If registration is refused, email
  builders@swiggy.in (or the competition organisers) to allow your redirect URI.
- Fallback: on Home, open "Sign-in not working?" and paste a bearer token obtained another way.

## What is simulated, honestly

- **Demo mode** returns simulated restaurants, menus and orders. Nothing is ordered.
- **Simulated students** (Ops dashboard) are flagged `simulated` everywhere and labelled in the UI.
  Say in your video that these stand in for other students. Do not present them as real users.
- **Rewards** are recorded and displayed, not issued. Issuance needs Swiggy approval.
- Items with variants or add-ons are not supported in the cart flow (one simple item per student).

## Safety rules built in

- Dry run defaults to ON in Live mode.
- Cart cap of Rs 1,000 (Builders Club v1) is checked before ordering.
- A student must tick an approval box before the order button works.
- Tokens are stored only in `data/swiggy_auth.json` on this computer. Never share or commit it.
- Swiggy submissions assign rights to Swiggy, so keep this repository private.

## Tests

```
pip install pytest
python -m pytest tests/test_app.py
```

`tests/mock_swiggy_server.py` and `tests/live_client_check.py` run the Live client against a local
mock MCP server to check the protocol plumbing without a Swiggy account:

```
python tests/mock_swiggy_server.py        # terminal 1
python tests/live_client_check.py         # terminal 2
```

## Project layout

```
Home.py                 entry, sign-in, checklist
pages/                  Student view, Ops dashboard, Handover desk, Group table, Economics
core/db.py              shared state (windows, intents, orders, events, MCP log)
core/mcp_client.py      Demo and Live MCP clients behind one interface
core/auth.py            Swiggy OAuth (PKCE + dynamic client registration)
core/logic.py           QR/OTP and the economics model from the deck
core/ui.py              theme and shared components
config.py               endpoints, assumptions
```
