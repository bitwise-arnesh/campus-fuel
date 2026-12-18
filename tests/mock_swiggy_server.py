from mcp.server.fastmcp import FastMCP
srv = FastMCP("mock-food", host="127.0.0.1", port=8765, streamable_http_path="/food")

@srv.tool()
def get_addresses() -> dict:
    return {"addresses":[{"id":"a1","addressLine":"Main gate desk","addressCategory":"Work"}],
            "pagination":{"page":1,"pageSize":10,"total":1,"hasMore":False},
            "resolution":{"defaultAddressId":"a1"}}
@srv.tool()
def search_restaurants(addressId: str, query: str) -> dict:
    return {"restaurants":[{"id":"r1","name":"Mock Rolls","availabilityStatus":"OPEN","cuisines":["Rolls"],"avgRating":4.2}]}
@srv.tool()
def get_restaurant_menu(restaurantId: str, addressId: str = "", page: int = 1) -> dict:
    return {"restaurant":{"id":"r1","name":"Mock Rolls"},"categories":[{"title":"Rolls","items":[
            {"id":"i1","name":"Egg roll","price":99,"inStock":1},
            {"id":"i2","name":"Custom roll","price":120,"inStock":1,"hasVariants":True}]}],"hasMore":False,"page":1,"pageSize":5,"totalCategories":1}
@srv.tool()
def update_food_cart(addressId: str, restaurantId: str, restaurantName: str, cartItems: list) -> dict:
    return {"ok": True, "n": len(cartItems)}
@srv.tool()
def get_food_cart(addressId: str, restaurantName: str = "") -> dict:
    return {"data":{"pricing":{"to_pay":119.0}}}
@srv.tool()
def get_payment_options(addressId: str = "") -> dict:
    return {"allMethods":[{"id":"upi.gpay","label":"Google Pay"},{"id":"Cash","label":"Cash"}],"cod":{"id":"Cash"}}
@srv.tool()
def place_food_order(addressId: str, paymentMethod: str, intentApp: str = "", generateUPIQR: bool = False) -> dict:
    return {"orderId":"MOCK-1","bridgeUrl":"https://example.invalid/pay","paasId":"P1","cartId":"C1","addressId":addressId,"lat":1.5,"lng":2.5,"pollingIntervalInMs":1000,"maxTimeToPollForInMs":5000,"echo":paymentMethod}
@srv.tool()
def check_payment_status(paasId: str, orderId: str, addressId: str = "", cartId: str = "", lat: float = 0, lng: float = 0) -> dict:
    return {"status":"success","terminal":True,"confirmed":True}
@srv.tool()
def confirm_order(orderId: str, addressId: str = "", cartId: str = "", lat: float = 0, lng: float = 0) -> dict:
    return {"status":"PLACED"}
@srv.tool()
def track_food_order(orderId: str) -> dict:
    return {"orders":[{"orderStatus":"Preparing","etaText":"20 min"}]}
@srv.tool()
def search_restaurants_dineout(latitude: float, longitude: float, query: str) -> dict:
    return {"latitude":latitude,"longitude":longitude,"restaurants":[{"id":"d1","name":"Mock Cafe","cuisines":["Cafe"],"rating":4.1}]}
@srv.tool()
def get_available_slots(restaurantId: str, date: str, latitude: float, longitude: float) -> dict:
    return {"slots":[{"reservationTime":"19:30","slotGroupName":"dinner","availableInventory":4,"deals":[{"isFree":True,"soldOut":False,"slotId":"s1","itemId":"it1"}]}]}
@srv.tool()
def book_table(restaurantId: str, slotId: str, itemId: str, reservationTime: str, guestCount: int, latitude: float, longitude: float) -> dict:
    return {"orderId":"BK-1"}
@srv.tool()
def fail_tool() -> dict:
    return {"success": False, "error": {"message": "Restaurant closed"}}

if __name__ == "__main__":
    srv.run(transport="streamable-http")
