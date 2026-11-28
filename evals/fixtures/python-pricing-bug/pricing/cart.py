"""Shopping cart pricing."""

COUPONS = {"SAVE10": 0.10}


def new_cart(customer_id, options={}):
    options.setdefault("coupons", [])
    return {"customer": customer_id, "items": [], "options": options}


def add_item(cart, sku, unit_price, quantity=1):
    cart["items"].append({"sku": sku, "unit_price": unit_price, "quantity": quantity})


def add_coupon(cart, code):
    if code not in COUPONS:
        raise ValueError(f"unknown coupon {code}")
    if code not in cart["options"]["coupons"]:
        cart["options"]["coupons"].append(code)


def total(cart):
    subtotal = sum(i["unit_price"] * i["quantity"] for i in cart["items"])
    discount = sum(COUPONS[c] for c in cart["options"]["coupons"])
    return round(subtotal * (1 - min(discount, 0.5)), 2)
