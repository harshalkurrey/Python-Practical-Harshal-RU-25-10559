# Name: Harshal
# Roll Number / ERP: RU-25-10559
# Unit: Unit 2
# Question: Q 2.1 - Modular Retail Inventory & Billing System

"""Main CLI driver for the Modular Retail Inventory & Billing System."""

import math
import sys
from datetime import datetime
from pathlib import Path

UNIT_DIR = str(Path(__file__).resolve().parent)
if UNIT_DIR not in sys.path:
    sys.path.insert(0, UNIT_DIR)

import billing_utils  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def show_cart_and_promo(cart: list[dict[str, object]]) -> None:
    """Display active cart items and set-based promotional category comparison."""
    if not cart:
        print("Your cart is currently empty.")
        return

    print("\n" + "-" * 68)
    print(f"{'Code':<8} {'Item Name':<24} {'Category':<13} {'Qty':>5} {'Total (₹)':>12}")
    print("-" * 68)
    for item in cart:
        print(
            f"{str(item['code']):<8} {str(item['name']):<24} {str(item['category']):<13} "
            f"{int(item['qty']):>5d} {float(item['line_total']):>12.2f}"
        )
    subtotal = math.fsum(float(item["line_total"]) for item in cart)
    print("-" * 68)
    print(f"Current Cart Subtotal: ₹{subtotal:.2f}")

    promo = billing_utils.analyze_cart_promotions(cart)
    print("\nSet Operations Summary (Cart vs. Promotions):")
    print(f"  Unique Purchased Categories : {promo['purchased_categories']}")
    print(f"  Matched Promo Categories (&): {promo['promo_categories_matched']}")
    print(f"  Missed Promo Categories (-) : {promo['promo_categories_missed']}")
    print(f"  Category Union (|)          : {promo['all_category_union']}")
    print(f"  Matched Promo Item Codes    : {promo['promo_items_matched']}")


def print_menu() -> None:
    """Display interactive billing menu."""
    now_label = datetime.now().strftime("%d-%b-%Y %H:%M")
    print(f"\n=== RETAIL INVENTORY & BILLING SYSTEM ({now_label}) ===")
    print("  1. View Store Inventory")
    print("  2. Add Item to Cart")
    print("  3. View Cart & Promotional Set Analysis")
    print("  4. Remove Item from Cart")
    print("  5. Checkout & Print Timestamped Invoice")
    print("  6. Exit")


def main() -> None:
    """Run the retail billing CLI loop."""
    inventory = billing_utils.create_default_inventory()
    cart: list[dict[str, object]] = []

    while True:
        print_menu()
        try:
            choice = input("Select an option (1-6): ").strip()
        except EOFError:
            print("\nSession closed.")
            break

        if choice == "1":
            billing_utils.display_inventory(inventory)
        elif choice == "2":
            billing_utils.display_inventory(inventory)
            code = input("Enter item code to add (e.g., E101): ").strip()
            qty_raw = input("Enter quantity: ").strip()
            try:
                qty = int(qty_raw)
            except ValueError:
                print("Invalid quantity: please enter a whole number.")
                continue
            success, message = billing_utils.add_to_cart(inventory, cart, code, qty)
            print(message)
        elif choice == "3":
            show_cart_and_promo(cart)
        elif choice == "4":
            if not cart:
                print("Cart is empty; nothing to remove.")
                continue
            code = input("Enter item code to remove from cart: ").strip()
            success, message = billing_utils.remove_from_cart(inventory, cart, code)
            print(message)
        elif choice == "5":
            if not cart:
                print("Cannot checkout with an empty cart.")
                continue
            summary = billing_utils.compute_bill_summary(cart)
            print(billing_utils.format_invoice(cart, summary))
            cart.clear()
            print("Checkout complete! Cart cleared for next customer.")
        elif choice == "6":
            print("Exiting Retail Billing System. Have a great day!")
            break
        else:
            print("Invalid option. Please choose between 1 and 6.")


if __name__ == "__main__":
    main()
