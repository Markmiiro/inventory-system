# ─────────────────────────────────────────────
#  Greenfield Trading Company
#  Small Business Inventory & Sales System
# ─────────────────────────────────────────────

import csv
import os
from datetime import date

# ── Constants ────────────────────────────────
INVENTORY_FILE    = "inventory.csv"
SALES_FILE        = "sales.csv"
LOW_STOCK_LIMIT   = 5
INVENTORY_HEADERS = ["id", "name", "category", "price", "quantity"]
SALES_HEADERS     = ["date", "product_id", "product_name", "quantity", "total"]

# ── Global lists (our in-memory database) ────
inventory = []
sales     = []


def load_inventory():
    """Load inventory records from CSV file into the global inventory list."""
    global inventory
    inventory = []
    if not os.path.exists(INVENTORY_FILE):
        return
    try:
        with open(INVENTORY_FILE, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                inventory.append({
                    "id"      : row["id"],
                    "name"    : row["name"],
                    "category": row["category"],
                    "price"   : float(row["price"]),
                    "quantity": int(row["quantity"])
                })
    except Exception as e:
        print(f"Error loading inventory: {e}")


def load_sales():
    """Load sales records from CSV file into the global sales list."""
    global sales
    sales = []
    if not os.path.exists(SALES_FILE):
        return
    try:
        with open(SALES_FILE, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                sales.append({
                    "date"        : row["date"],
                    "product_id"  : row["product_id"],
                    "product_name": row["product_name"],
                    "quantity"    : int(row["quantity"]),
                    "total"       : float(row["total"])
                })
    except Exception as e:
        print(f"Error loading sales: {e}")


def save_inventory():
    """Save the current inventory list to CSV file."""
    try:
        with open(INVENTORY_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=INVENTORY_HEADERS)
            writer.writeheader()
            writer.writerows(inventory)
    except Exception as e:
        print(f"Error saving inventory: {e}")


def save_sales():
    """Save the current sales list to CSV file."""
    try:
        with open(SALES_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=SALES_HEADERS)
            writer.writeheader()
            writer.writerows(sales)
    except Exception as e:
        print(f"Error saving sales: {e}")

def generate_id():
    """Auto-generate a unique product ID in the format PRD-XXXX."""
    if not inventory:
        return "PRD-0001"
    last_id = inventory[-1]["id"]        # e.g. "PRD-0007"
    number  = int(last_id.split("-")[1]) # "0007" → 7
    return f"PRD-{number + 1:04d}"       # 8 → "PRD-0008"


def add_product():
    """Register a new product and add it to the inventory list."""
    print("\n--- Add New Product ---")
    try:
        name     = input("Product name     : ").strip()
        category = input("Category         : ").strip()

        if not name or not category:
            print("Error: Name and category cannot be empty.")
            return

        price_input = input("Unit price (UGX) : ").strip()
        price       = float(price_input)
        if price <= 0:
            print("Error: Price must be greater than zero.")
            return

        qty_input = input("Quantity in stock: ").strip()
        quantity  = int(qty_input)
        if quantity < 0:
            print("Error: Quantity cannot be negative.")
            return

    except ValueError:
        print("Error: Invalid number entered.")
        return

    product_id = generate_id()
    product    = {
        "id"      : product_id,
        "name"    : name,
        "category": category,
        "price"   : price,
        "quantity": quantity
    }
    inventory.append(product)
    save_inventory()
    print(f"\n  ✓ Product added successfully! ID assigned: {product_id}")
def view_inventory():
    """Display all products in a formatted table with low stock warnings."""
    print("\n--- Current Inventory ---")

    if not inventory:
        print("  No products found.")
        return

    # Table header
    print(f"\n  {'ID':<12} {'Name':<20} {'Category':<15} {'Price (UGX)':>12} {'Stock':>7}  {'Status'}")
    print("  " + "-" * 75)

    for product in inventory:
        status = "*** LOW STOCK ***" if product["quantity"] <= LOW_STOCK_LIMIT else ""
        print(
            f"  {product['id']:<12} "
            f"{product['name']:<20} "
            f"{product['category']:<15} "
            f"{product['price']:>12,.2f} "
            f"{product['quantity']:>7}  "
            f"{status}"
        )

    print("  " + "-" * 75)
    print(f"  Total products: {len(inventory)}")


def low_stock_alert():
    """Display all products with stock at or below LOW_STOCK_LIMIT."""
    print("\n--- Low Stock Alert ---")

    low_items = [p for p in inventory if p["quantity"] <= LOW_STOCK_LIMIT]

    if not low_items:
        print("  ✓ All products are sufficiently stocked.")
        return

    print(f"\n  {'ID':<12} {'Name':<20} {'Stock':>7}  {'Recommended Restock':>20}")
    print("  " + "-" * 65)

    for product in low_items:
        restock = 50 - product["quantity"]
        print(
            f"  {product['id']:<12} "
            f"{product['name']:<20} "
            f"{product['quantity']:>7}  "
            f"{restock:>20} units"
        )

    print("  " + "-" * 65)
    print(f"  {len(low_items)} item(s) need restocking.")       
def find_product(product_id):
    """Find and return a product dictionary by its ID, or None if not found."""
    for product in inventory:
        if product["id"] == product_id.upper():
            return product
    return None


def record_sale():
    """Record a sale, deduct stock and save both inventory and sales log."""
    print("\n--- Record Sale ---")

    product_id = input("Enter Product ID (e.g. PRD-0001): ").strip().upper()
    product    = find_product(product_id)

    if product is None:
        print(f"  Error: Product '{product_id}' not found.")
        return

    print(f"  Found: {product['name']} | Price: {product['price']:,.2f} UGX | Stock: {product['quantity']}")

    try:
        qty_input = input("Quantity to sell : ").strip()
        quantity  = int(qty_input)
        if quantity <= 0:
            print("Error: Quantity must be greater than zero.")
            return
    except ValueError:
        print("Error: Please enter a valid whole number.")
        return

    if quantity > product["quantity"]:
        raise Exception(
            f"Insufficient stock! Requested {quantity} but only {product['quantity']} available."
        )

    product["quantity"] -= quantity
    total = quantity * product["price"]

    sale = {
        "date"        : str(date.today()),
        "product_id"  : product["id"],
        "product_name": product["name"],
        "quantity"    : quantity,
        "total"       : total
    }
    sales.append(sale)
    save_inventory()
    save_sales()

    print(f"\n  ✓ Sale recorded!")
    print(f"    {quantity} x {product['name']} = {total:,.2f} UGX")
    print(f"    Remaining stock: {product['quantity']}")


def update_stock():
    """Manually add units to an existing product's stock."""
    print("\n--- Update Stock ---")

    product_id = input("Enter Product ID: ").strip().upper()
    product    = find_product(product_id)

    if product is None:
        print(f"  Error: Product '{product_id}' not found.")
        return

    print(f"  Found: {product['name']} | Current stock: {product['quantity']}")

    try:
        qty_input    = input("Units to add     : ").strip()
        units_to_add = int(qty_input)
        if units_to_add <= 0:
            print("Error: Units to add must be greater than zero.")
            return
    except ValueError:
        print("Error: Please enter a valid whole number.")
        return

    product["quantity"] += units_to_add
    save_inventory()

    print(f"\n  ✓ Stock updated!")
    print(f"    {product['name']} | New stock level: {product['quantity']}")
def sales_report():
    """Display all sales transactions for a specified date with totals."""
    print("\n--- Sales Report ---")

    report_date = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip()

    if not report_date:
        report_date = str(date.today())

    # Filter sales for the chosen date
    daily_sales = [s for s in sales if s["date"] == report_date]

    if not daily_sales:
        print(f"\n  No sales recorded for {report_date}.")
        return

    # Display header
    print(f"\n  Sales Report for: {report_date}")
    print(f"\n  {'Product ID':<12} {'Product Name':<20} {'Qty':>6} {'Total (UGX)':>14}")
    print("  " + "-" * 58)

    total_units   = 0
    total_revenue = 0.0

    for sale in daily_sales:
        print(
            f"  {sale['product_id']:<12} "
            f"{sale['product_name']:<20} "
            f"{sale['quantity']:>6} "
            f"{sale['total']:>14,.2f}"
        )
        total_units   += sale["quantity"]
        total_revenue += sale["total"]

    # Display totals
    print("  " + "-" * 58)
    print(f"  {'TOTAL UNITS SOLD':<34} {total_units:>6}")
    print(f"  {'TOTAL REVENUE':<34} {total_revenue:>14,.2f} UGX")
    print("  " + "=" * 58)
def load_sample_products():
    """Pre-load 10 sample products on first run if inventory is empty."""
    sample_products = [
        {"name": "Notebook",        "category": "Stationery",   "price": 5000.0,  "quantity": 50},
        {"name": "Pen",             "category": "Stationery",   "price": 500.0,   "quantity": 3},
        {"name": "Stapler",         "category": "Stationery",   "price": 3000.0,  "quantity": 20},
        {"name": "Printer Paper",   "category": "Stationery",   "price": 25000.0, "quantity": 15},
        {"name": "Highlighter",     "category": "Stationery",   "price": 2000.0,  "quantity": 5},
        {"name": "Calculator",      "category": "Electronics",  "price": 45000.0, "quantity": 10},
        {"name": "USB Flash Drive", "category": "Electronics",  "price": 35000.0, "quantity": 4},
        {"name": "Office Chair",    "category": "Furniture",    "price": 250000.0,"quantity": 2},
        {"name": "Desk Lamp",       "category": "Electronics",  "price": 55000.0, "quantity": 8},
        {"name": "File Folder",     "category": "Stationery",   "price": 1500.0,  "quantity": 30},
    ]

    for item in sample_products:
        product_id = generate_id()
        inventory.append({
            "id"      : product_id,
            "name"    : item["name"],
            "category": item["category"],
            "price"   : item["price"],
            "quantity": item["quantity"]
        })
    save_inventory()
    print("  ✓ Sample products loaded successfully!")


def show_menu():
    """Display the main menu options."""
    print("\n" + "=" * 45)
    print("   GREENFIELD TRADING COMPANY")
    print("   Inventory & Sales System")
    print("=" * 45)
    print("  [1] Add Product")
    print("  [2] Record Sale")
    print("  [3] Update Stock")
    print("  [4] View Inventory")
    print("  [5] Sales Report")
    print("  [6] Low Stock Alert")
    print("  [0] Save & Exit")
    print("=" * 45)


def main():
    """Main entry point — load data, show menu and route user choices."""
    print("\n  Starting Greenfield Inventory System...")
    load_inventory()
    load_sales()

    # First run — load sample products if inventory is empty
    if not inventory:
        print("  No inventory found. Loading sample products...")
        load_sample_products()

    while True:
        show_menu()
        choice = input("  Enter choice: ").strip()

        if choice == "1":
            add_product()

        elif choice == "2":
            try:
                record_sale()
            except Exception as e:
                print(f"\n  Error: {e}")

        elif choice == "3":
            update_stock()

        elif choice == "4":
            view_inventory()

        elif choice == "5":
            sales_report()

        elif choice == "6":
            low_stock_alert()

        elif choice == "0":
            save_inventory()
            save_sales()
            print("\n  ✓ Data saved. Goodbye!")
            break

        else:
            print("\n  Error: Please enter a number from the menu (0-6).")


# ── Program entry point ───────────────────────
main()                 