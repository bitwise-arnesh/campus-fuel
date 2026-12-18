import os, sys, time
import pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
os.environ["SWIGGY_MCP_BASE"] = "http://127.0.0.1:8765"
from core import auth, db, mcp_client
mcp_client.SERVER_PATHS["dineout"] = "food"  # the mock serves every tool on one path
db.init(); db.reset_all()
auth.save_manual_token("test-token")
m = mcp_client.LiveMCP()
a = m.addresses(); print("addresses", a)
r = m.search_restaurants("a1","rolls"); print("search", r)
menu = m.menu("a1","r1"); print("menu", menu)
assert [i["has_variants"] for i in menu]==[False,True]
print("cart upd", m.update_cart("a1","r1","Mock Rolls","i1"))
c = m.cart("a1","Mock Rolls"); print("cart", c["to_pay"]); assert c["to_pay"]==119.0
po = m.payment_options("a1"); print("pay", po["methods"])
for meth in po["methods"]:
    o = m.place_order("a1", meth); print("order", meth["kind"], o["order_id"], o["raw"].get("echo"))
st = m.payment_status(o); print("status", st["status"], st["terminal"])
print("confirm", m.confirm(o))
print("track", m.track("MOCK-1"))
d = m.dineout_search(12.9,77.5,"cafe"); print("dine", d["restaurants"])
sl = m.dineout_slots("d1","2026-12-20",12.9,77.5); print("slots", sl)
print("book", m.dineout_book("d1", sl[0], 6, 12.9, 77.5)["order_id"])
try:
    m._call("food","fail_tool",{})
except mcp_client.MCPError as e:
    print("error path ok:", e)
log = db.list_mcp_log(40); print("logged", len(log), "ok", sum(r["ok"] for r in log))
auth.clear()
