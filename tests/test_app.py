"""Headless tests: every page loads in Demo mode and the full journey works."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from streamlit.testing.v1 import AppTest
from core import db, logic, demo_data

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def page(name): return os.path.join(ROOT, name)

def run_page(name):
    """Start from Home.py (the real entrypoint) and switch to a page, like a browser would."""
    at = AppTest.from_file(page("Home.py"), default_timeout=60).run()
    if name != "Home.py":
        at.switch_page(name).run()
    return at
T = 60

def no_exc(at, label):
    assert not at.exception, f"{label}: {[e.value for e in at.exception]}"

def test_pages_load():
    db.init(); db.reset_all()
    for p in ["Home.py","pages/1_Student_view.py","pages/2_Ops_dashboard.py","pages/3_Handover_desk.py","pages/4_Group_table.py","pages/5_Economics.py"]:
        at = run_page(p)
        no_exc(at, p)

def test_logic():
    c = logic.contribution(350, 0.077)
    assert abs(c-26.95)<1e-9
    assert abs(logic.margin_per_order(0.55,c,10,5,True)-9.8225)<1e-6
    assert abs(logic.margin_per_order(0.55,c,10,5,False)-(-0.1775))<1e-6
    assert round(logic.desk_breakeven(9.8225,600))==61
    assert round(logic.scale_scenario(100,8,40,9.8225))==3771840
    assert logic.parse_handover("CF|1|7|1234")==(7,"1234")
    assert logic.parse_handover(" 4821 ")==(None,"4821")
    assert len(logic.qr_png("CF|1|7|1234"))>200

def test_window_state_machine():
    db.init(); db.reset_all()
    wid = db.create_window("food_drop","t","gate",3,10,True,30,15)
    assert db.evaluate_window(wid)["status"]=="open"
    db.add_intent(wid,"a"); db.add_intent(wid,"b")
    assert db.get_window(wid)["status"]=="open"
    db.add_intent(wid,"c")
    assert db.get_window(wid)["status"]=="unlocked"
    # missed path
    w2 = db.create_window("food_drop","t2","gate",5,10,True,30,15)
    db.add_intent(w2,"x"); db.fast_forward_cutoff(w2)
    assert db.get_window(w2)["status"]=="missed"
    # pause / resume
    w3 = db.create_window("food_drop","t3","gate",5,10,True,30,15)
    db.pause_window(w3,"closed"); assert db.get_window(w3)["status"]=="paused"
    db.resume_window(w3); assert db.get_window(w3)["status"]=="open"
    # withdraw reduces count
    i = db.add_intent(w3,"y"); db.withdraw_intent(i,w3,"y"); assert db.count_intents(w3)==0

def test_orders_and_handover():
    db.init(); db.reset_all()
    wid = db.create_window("food_drop","t","gate",4,10,True,30,15)
    db.simulate_intents(wid,4,demo_data.SIM_CATALOGUE)
    assert db.get_window(wid)["status"]=="unlocked"
    o,e = db.simulate_orders(wid,0.75); assert (o,e)==(3,1)
    ords = db.list_orders(wid); assert len(ords)==3
    assert db.verify_handover(wid,"0000x") is None
    rec = db.verify_handover(wid, ords[0]["otp"], ords[0]["id"]); assert rec and rec["status"]=="collected"
    assert db.verify_handover(wid, ords[0]["otp"], ords[0]["id"]) is None  # cannot collect twice
    s = db.window_stats(wid); assert s["orders"]==3 and s["collected"]==1 and s["waiting"]==2

def test_ops_page_flow():
    db.init(); db.reset_all()
    at = run_page("pages/2_Ops_dashboard.py")
    no_exc(at,"ops initial")
    at.number_input[0].set_value(3)       # N
    at.button[0].click().run()            # create window (form submit is first button)
    no_exc(at,"ops create")
    assert db.list_windows("food_drop")

def test_student_full_journey_demo():
    db.init(); db.reset_all()
    wid = db.create_window("food_drop","Late-night drop","Main gate desk",3,10,True,30,15)
    at = run_page("pages/1_Student_view.py")
    no_exc(at,"student open")
    # register intent
    reg = [b for b in at.button if "Register intent" in b.label]; assert reg, [b.label for b in at.button]
    reg[0].click().run(); no_exc(at,"student register")
    assert db.find_intent(wid,"Student 1")
    # others join -> unlock
    db.simulate_intents(wid,2,demo_data.SIM_CATALOGUE)
    assert db.get_window(wid)["status"]=="unlocked"
    at = run_page("pages/1_Student_view.py"); no_exc(at,"student unlocked")
    build = [b for b in at.button if "Build my cart" in b.label]; assert build
    build[0].click().run(); no_exc(at,"cart")
    approve = at.checkbox[0]; approve.check().run()
    place = [b for b in at.button if "Place order" in b.label][0]
    place.click().run(); no_exc(at,"placed")
    o = db.find_order(wid,"Student 1"); assert o and o["otp"] and o["mcp_order_id"].startswith("DEMO-")
    assert any(r["tool"]=="place_food_order" for r in db.list_mcp_log(50))
    # desk collects
    rec = db.verify_handover(wid,o["otp"],o["id"]); assert rec

def test_group_table_demo():
    db.init(); db.reset_all()
    at = run_page("pages/4_Group_table.py"); no_exc(at,"group initial")
