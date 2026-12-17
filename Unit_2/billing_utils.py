# Name: Harshal
# Roll Number / ERP: RU-25-10559
# Unit: Unit 2
# Question: Q 2.1 - Modular Retail Inventory & Billing System

"""Reusable inventory, cart, set-analysis, and tax/discount utilities for billing."""

import math
from datetime import datetime

GST_RATE = 0.18
PROMO_CATEGORIES = {"Electronics", "Stationery", "Organic"}
PROMO_ITEM_CODES = {"E101", "S201", "G302"}


def create_default_inventory() -> dict[str, dict[str, object]]:
    """Return initial store inventory stored as a nested dictionary."""
    return {
        "E101": {"name": "Wireless Mouse", "price": 799.00, "stock": 15, "category": "Electronics"},
        "E102": {"name": "USB-C Hub", "price": 1499.00, "stock": 10, "category": "Electronics"},
        "S201": {"name": "Scientific Notebook", "price": 249.00, "stock": 30, "category": "Stationery"},
        "S202": {"name": "Gel Pen Pack (10)", "price": 180.00, "stock": 25, "category": "Stationery"},
        "G301": {"name": "Basmati Rice (5 kg)", "price": 650.00, "stock": 20, "category": "Groceries"},
        "G302": {"name": "Organic Honey (500 g)", "price": 450.00, "stock": 12, "category": "Organic"},
        "H401": {"name": "Steel Water Bottle", "price": 599.00, "stock": 18, "category": "HomeCare"},
    }


def display_inventory(inventory: dict[str, dict[str, object]]) -> None:
    """Print store inventory in a formatted table."""
    print("\n" + "-" * 74)
    print(f"{'Code':<8} {'Item Name':<25} {'Category':<14} {'Price (₹)':>12} {'Stock':>8}")
    print("-" * 74)
    for code, details in inventory.items():
        promo_tag = " *" if code in PROMO_ITEM_CODES else ""
        print(
            f"{code:<8} {str(details['name']) + promo_tag:<25} "
            f"{str(details['category']):<14} {float(details['price']):>12.2f} "
            f"{int(details['stock']):>8d}"
        )
    print("-" * 74)
    print("  (* indicates promotional catalog item)")


def add_to_cart(
    inventory: dict[str, dict[str, object]],
    cart: list[dict[str, object]],
    code: str,
    quantity: int,
) -> tuple[bool, str]:
    """Add quantity of an item to cart and deduct stock from inventory."""
    normalized_code = code.strip().upper()
    if normalized_code not in inventory:
        return False, f"Item code '{normalized_code}' not found in inventory."
    if quantity <= 0:
        return False, "Quantity must be a positive integer."

    product = inventory[normalized_code]
    available = int(product["stock"])
    if quantity > available:
        return False, f"Insufficient stock for {product['name']} (available: {available})."

    product["stock"] = available - quantity
    unit_price = float(product["price"])

    for entry in cart:
        if entry["code"] == normalized_code:
            entry["qty"] = int(entry["qty"]) + quantity
            entry["line_total"] = round(int(entry["qty"]) * unit_price, 2)
            return True, f"Updated {product['name']} quantity in cart (total qty: {entry['qty']})."

    cart.append(
        {
            "code": normalized_code,
            "name": str(product["name"]),
            "category": str(product["category"]),
            "qty": quantity,
            "unit_price": unit_price,
            "line_total": round(quantity * unit_price, 2),
        }
    )
    return True, f"Added {quantity} x {product['name']} to cart."


def remove_from_cart(
    inventory: dict[str, dict[str, object]],
    cart: list[dict[str, object]],
    code: str,
) -> tuple[bool, str]:
    """Remove an item from cart and restore its stock back to inventory."""
    normalized_code = code.strip().upper()
    for idx, entry in enumerate(cart):
        if entry["code"] == normalized_code:
            restored_qty = int(entry["qty"])
            inventory[normalized_code]["stock"] = int(inventory[normalized_code]["stock"]) + restored_qty
            removed = cart.pop(idx)
            return True, f"Removed {removed['name']} ({restored_qty} units) from cart."
    return False, f"Item code '{normalized_code}' is not currently in your cart."


def analyze_cart_promotions(cart: list[dict[str, object]]) -> dict[str, set[str]]:
    """Use set operations to compare cart categories/items against promotions."""
    purchased_categories = {str(item["category"]) for item in cart}
    purchased_codes = {str(item["code"]) for item in cart}

    return {
        "purchased_categories": purchased_categories,
        "promo_categories_matched": purchased_categories & PROMO_CATEGORIES,
        "promo_categories_missed": PROMO_CATEGORIES - purchased_categories,
        "all_category_union": purchased_categories | PROMO_CATEGORIES,
        "promo_items_matched": purchased_codes & PROMO_ITEM_CODES,
        "non_promo_items": purchased_codes - PROMO_ITEM_CODES,
    }


def get_tiered_discount_rate(subtotal: float) -> tuple[float, str]:
    """Return tiered discount rate and label based on cart subtotal."""
    if subtotal >= 5000.0:
        return 0.15, "Platinum Tier (15% off >= ₹5,000)"
    if subtotal >= 2000.0:
        return 0.10, "Gold Tier (10% off >= ₹2,000)"
    if subtotal >= 1000.0:
        return 0.05, "Silver Tier (5% off >= ₹1,000)"
    return 0.00, "Standard Tier (0% off < ₹1,000)"


def compute_bill_summary(cart: list[dict[str, object]]) -> dict[str, object]:
    """Calculate subtotal, tiered discount, promo bonus, GST, and grand total."""
    subtotal = round(math.fsum(float(item["line_total"]) for item in cart), 2)
    tier_rate, tier_label = get_tiered_discount_rate(subtotal)
    promo_analysis = analyze_cart_promotions(cart)

    # Grant an extra 2% bundle discount when 2+ promotional categories are bought.
    promo_bonus_rate = 0.02 if len(promo_analysis["promo_categories_matched"]) >= 2 else 0.0
    total_discount_rate = tier_rate + promo_bonus_rate
    discount_amount = round(subtotal * total_discount_rate, 2)
    taxable_amount = round(subtotal - discount_amount, 2)
    gst_amount = round(taxable_amount * GST_RATE, 2)
    grand_total = round(taxable_amount + gst_amount, 2)
    loyalty_points = math.floor(grand_total / 100.0)

    return {
        "subtotal": subtotal,
        "tier_rate": tier_rate,
        "tier_label": tier_label,
        "promo_bonus_rate": promo_bonus_rate,
        "discount_amount": discount_amount,
        "taxable_amount": taxable_amount,
        "gst_amount": gst_amount,
        "grand_total": grand_total,
        "loyalty_points": loyalty_points,
        "promo_analysis": promo_analysis,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def format_invoice(cart: list[dict[str, object]], summary: dict[str, object]) -> str:
    """Format a complete timestamped retail invoice string."""
    promo = summary["promo_analysis"]
    lines = [
        "\n" + "=" * 74,
        "                     HARSHAL RETAIL MART - TAX INVOICE",
        "=" * 74,
        f"Invoice Timestamp : {summary['timestamp']}",
        "-" * 74,
        f"{'Code':<8} {'Item':<24} {'Category':<12} {'Qty':>5} {'Rate(₹)':>10} {'Total(₹)':>11}",
        "-" * 74,
    ]
    for item in cart:
        lines.append(
            f"{str(item['code']):<8} {str(item['name']):<24} {str(item['category']):<12} "
            f"{int(item['qty']):>5d} {float(item['unit_price']):>10.2f} "
            f"{float(item['line_total']):>11.2f}"
        )

    lines.extend(
        [
            "-" * 74,
            f"{'Subtotal':<52} : ₹{float(summary['subtotal']):>12.2f}",
            f"{summary['tier_label']:<52} : -₹{float(summary['subtotal']) * float(summary['tier_rate']):>11.2f}",
            f"{'Promo Multi-Category Bonus (2%)':<52} : -₹{float(summary['subtotal']) * float(summary['promo_bonus_rate']):>11.2f}",
            f"{'Taxable Value':<52} : ₹{float(summary['taxable_amount']):>12.2f}",
            f"{'GST (18%)':<52} : +₹{float(summary['gst_amount']):>11.2f}",
            "-" * 74,
            f"{'GRAND TOTAL (INR)':<52} : ₹{float(summary['grand_total']):>12.2f}",
            f"{'Loyalty Points Earned':<52} : {int(summary['loyalty_points']):>13d}",
            "-" * 74,
            "Promotional Set Analysis:",
            f"  Purchased Categories  : {sorted(promo['purchased_categories'])}",
            f"  Promo Intersection (&): {sorted(promo['promo_categories_matched'])}",
            f"  Promo Missed (-)      : {sorted(promo['promo_categories_missed'])}",
            f"  All Categories (|)    : {sorted(promo['all_category_union'])}",
            f"  Promo Items Matched   : {sorted(promo['promo_items_matched'])}",
            "=" * 74,
        ]
    )
    return "\n".join(lines)
