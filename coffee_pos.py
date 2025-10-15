"""
Coffee Shop Order System (CMD)
- Uses InquirerPy for interactive menus (arrow keys, space, enter)
- Uses colorama for text colors
- Functions separated for clarity
- Bills are saved as .txt files and daily sales are logged
"""

import os
import sys
import json
from questionary import Choice
from datetime import datetime
from InquirerPy import inquirer
from InquirerPy.base.control import Choice
from colorama import init as colorama_init, Fore, Style

# Initialize colorama for Windows
colorama_init(autoreset=True)

# ------------------------------
# Data: Menu and prices (easy to edit)
# ------------------------------
MENU_ITEMS = [
    {"name": "Espresso", "price": 40},
    {"name": "Latte", "price": 60},
    {"name": "Cappuccino", "price": 60},
    {"name": "Matcha Latte", "price": 70},
    {"name": "Chocolate", "price": 65},
]

ADD_ONS = [
    {"name": "Whipped Cream", "price": 10},
    {"name": "Extra Shot", "price": 15},
    {"name": "Extra Syrup", "price": 5},
]

DATA_DIR = "coffee_data"
SALES_FILE = os.path.join(DATA_DIR, "daily_sales.json")

# Create directory if not exists
os.makedirs(DATA_DIR, exist_ok=True)

# ------------------------------
# Utility functions
# ------------------------------
def format_currency(amount: float) -> str:
    """Format price as string 'xx Baht'"""
    return f"{int(amount)} Baht" if float(amount).is_integer() else f"{amount:.2f} Baht"

def load_sales():
    """Load sales JSON file"""
    if not os.path.exists(SALES_FILE):
        return {}
    with open(SALES_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_sales(sales_data):
    """Save sales JSON file"""
    with open(SALES_FILE, "w", encoding="utf-8") as f:
        json.dump(sales_data, f, ensure_ascii=False, indent=2)

def next_order_number():
    """Generate next order number per day"""
    sales = load_sales()
    today = datetime.now().strftime("%Y-%m-%d")
    day_sales = sales.get(today, [])
    return f"{today.replace('-', '')}_{len(day_sales) + 1:03d}"

# ------------------------------
# Page functions
# ------------------------------
def show_menu():
    """
    Welcome Page
    - Use arrow keys ↑ ↓ to navigate
    """
    os.system("cls" if os.name == "nt" else "clear")
    title = f"{Fore.GREEN}{Style.BRIGHT}☕ Coffee Harmony Shop{Style.RESET_ALL}"
    print("=" * 50)
    print(f"{title:^50}")
    print("=" * 50)
    print()

    choices = [
        Choice("order", "Place Order"),
        Choice("menu", "View Drink Menu"),
        Choice("sales", "View Daily Sales"),
        Choice("exit", "Exit System"),
    ]

    result = inquirer.select(
        message="Please choose an option (use ↑ ↓ and Enter):",
        choices=choices,
        pointer="▶",
        invalid_message="Please select a valid option",
        qmark="",
    ).execute()

    return result

def view_menu_page():
    """Display the drink menu (view only)"""
    os.system("cls" if os.name == "nt" else "clear")
    print(f"{Fore.CYAN}{Style.BRIGHT}Drink Menu{Style.RESET_ALL}")
    print("-" * 40)
    for item in MENU_ITEMS:
        print(f"{item['name']:<20} - {format_currency(item['price'])}")
    print("-" * 40)
    input("Press Enter to return to main menu...")

def show_daily_sales():
    """Display daily sales summary"""
    os.system("cls" if os.name == "nt" else "clear")
    sales = load_sales()
    today = datetime.now().strftime("%Y-%m-%d")
    day_sales = sales.get(today, [])
    print(f"{Fore.MAGENTA}{Style.BRIGHT}Daily Sales for {today}{Style.RESET_ALL}")
    print("-" * 50)
    total = 0
    if not day_sales:
        print("No sales yet today.")
    else:
        for ord in day_sales:
            print(f"Order {ord['order_no']}: {ord['total_str']}  (Paid: {ord['paid_str']})")
            total += ord["total"]
        print("-" * 50)
        print(f"Total sales today: {format_currency(total)}")
    input("\nPress Enter to return to main menu...")

def order_page():
    """
    Place a new order
    - Select drinks (multi-select)
    - Specify quantity for each item
    - Returns order_list (list of dicts)
    """
    os.system("cls" if os.name == "nt" else "clear")
    print(f"{Fore.GREEN}{Style.BRIGHT}New Order{Style.RESET_ALL}")
    print("-" * 50)

    choices = [Choice(value=i, name=f"{item['name']} - {format_currency(item['price'])}") for i, item in enumerate(MENU_ITEMS)]
    selected_indices = inquirer.checkbox(
        message="Select drinks (use Space to select, Enter to confirm):",
        choices=choices,
        transformer=lambda result: f"{len(result)} items selected",
        qmark="",
    ).execute()

    if not selected_indices:
        print(f"{Fore.RED}No items selected - order canceled{Style.RESET_ALL}")
        input("Press Enter to return to main menu...")
        return None

    order_list = []
    for idx in selected_indices:
        item = MENU_ITEMS[idx]
        default_amount = "1"
        while True:
            try:
                amt = inquirer.text(
                    message=f"Quantity for {item['name']} (unit price {format_currency(item['price'])}):",
                    default=default_amount,
                    qmark="",
                ).execute()
                qty = int(amt)
                if qty <= 0:
                    raise ValueError
                break
            except ValueError:
                print(f"{Fore.RED}Please enter a positive integer{Style.RESET_ALL}")
        order_list.append({
            "menu_index": idx,
            "name": item["name"],
            "price": item["price"],
            "quantity": qty,
            "addons_per_cup": [ [] for _ in range(qty) ]
        })

    return order_list

def add_on_page(order_list):
    """
    Add-on page
    - For each cup, select add-ons (multi-select)
    """
    if not order_list:
        return order_list

    os.system("cls" if os.name == "nt" else "clear")
    print(f"{Fore.CYAN}{Style.BRIGHT}Add-ons Selection{Style.RESET_ALL}")
    print("-" * 60)
    print("For each cup, choose add-ons (Space select/deselect, Enter confirm)")

    for order_item in order_list:
        name = order_item["name"]
        qty = order_item["quantity"]
        for cup_idx in range(qty):
            msg = f"{name} — Cup {cup_idx + 1} of {qty}"
            choices = [Choice(value=i, name=f"{a['name']} (+{a['price']})") for i, a in enumerate(ADD_ONS)]
            chosen = inquirer.checkbox(
                message=msg,
                choices=choices,
                instruction="Space select • ↑↓ move • Enter confirm",
                qmark="",
            ).execute()
            selected_addons = [ADD_ONS[i] for i in chosen]
            order_item["addons_per_cup"][cup_idx] = selected_addons

    return order_list

def calculate_total(order_list):
    """Calculate total price including add-ons"""
    total = 0
    for item in order_list:
        base = item["price"]
        qty = item["quantity"]
        total += base * qty
        for cup_addons in item["addons_per_cup"]:
            for a in cup_addons:
                total += a["price"]
    return total

def confirm_order(order_list):
    """
    Confirm order page
    - Show order summary and total price
    - Options: Confirm / Edit / Cancel
    """
    os.system("cls" if os.name == "nt" else "clear")
    print(f"{Fore.GREEN}{Style.BRIGHT}Confirm Order{Style.RESET_ALL}")
    print("-" * 50)
    if not order_list:
        print("No items in the order")
        input("Press Enter to return...")
        return False

    for item in order_list:
        print(f"{Style.BRIGHT}{item['name']}{Style.RESET_ALL} x{item['quantity']}  @ {format_currency(item['price'])}")
        for i, cup_addons in enumerate(item["addons_per_cup"]):
            if cup_addons:
                add_names = ", ".join([f"{a['name']} (+{a['price']})" for a in cup_addons])
                print(f"  - Cup {i+1} Add-ons: {add_names}")

    total = calculate_total(order_list)
    print("-" * 50)
    print(f"{Fore.YELLOW}Total: {format_currency(total)}{Style.RESET_ALL}")

    action = inquirer.select(
        message="Proceed or edit order?",
        choices=[
            Choice("confirm", "Confirm Order"),
            Choice("edit", "Edit Order"),
            Choice("cancel", "Cancel Order"),
        ],
        qmark="",
        pointer="▶",
    ).execute()

    if action == "confirm":
        return True
    elif action == "edit":
        return None
    else:
        return False

def payment_page(order_list):
    """
    Payment page
    - Show total
    - Accept payment
    - Calculate change
    """
    total = calculate_total(order_list)
    os.system("cls" if os.name == "nt" else "clear")
    print(f"{Fore.BLUE}{Style.BRIGHT}Payment{Style.RESET_ALL}")
    print("-" * 50)
    print(f"Total amount due: {format_currency(total)}")
    while True:
        paid_str = inquirer.text(
            message="Enter payment amount:",
            qmark="",
            validate=lambda val: val.replace(".", "", 1).isdigit() and float(val) >= 0 or "Please enter a valid amount"
        ).execute()
        paid = float(paid_str)
        if paid < total:
            print(f"{Fore.RED}Insufficient payment. Must pay at least {format_currency(total)}{Style.RESET_ALL}")
            cont = inquirer.confirm(message="Try again or cancel payment?", default=True).execute()
            if not cont:
                return None
        else:
            change = paid - total
            print(f"{Fore.GREEN}Paid: {format_currency(paid)}  Change: {format_currency(change)}{Style.RESET_ALL}")
            input("Press Enter to print bill...")
            return {"total": total, "paid": paid, "change": change}

def print_bill(order_list, payment_info, order_no=None, save_to_file=True):
    """
    Print and save bill
    """
    if order_no is None:
        order_no = next_order_number()
    lines = []
    lines.append("-" * 40)
    lines.append("     ☕ Coffee Harmony Shop")
    lines.append("-" * 40)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines.append(f"Order No: {order_no}")
    lines.append(f"Date/Time: {timestamp}")
    lines.append("")
    lines.append("Items:")
    for item in order_list:
        item_total_base = item["price"] * item["quantity"]
        lines.append(f" - {item['name']} x{item['quantity']}  @ {format_currency(item['price'])}")
        for i, cup_addons in enumerate(item["addons_per_cup"]):
            if cup_addons:
                addon_str = ", ".join([f"{a['name']} (+{a['price']})" for a in cup_addons])
                lines.append(f"    * Cup {i+1} Add-ons: {addon_str}")
    lines.append("")
    lines.append(f"Total: {format_currency(payment_info['total'])}")
    lines.append(f"Paid: {format_currency(payment_info['paid'])}")
    lines.append(f"Change: {format_currency(payment_info['change'])}")
    lines.append("-" * 40)
    lines.append("  Thank you for visiting ❤️")
    lines.append("-" * 40)

    # Display
    os.system("cls" if os.name == "nt" else "clear")
    for l in lines:
        if "Coffee Harmony Shop" in l:
            print(f"{Fore.GREEN}{Style.BRIGHT}{l}{Style.RESET_ALL}")
        elif "Total:" in l:
            print(f"{Fore.YELLOW}{l}{Style.RESET_ALL}")
        else:
            print(l)

    # Save file
    if save_to_file:
        filename = f"order_{order_no}.txt"
        filepath = os.path.join(DATA_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"\nBill saved as: {filepath}")

    # Save to daily sales
    sales = load_sales()
    today = datetime.now().strftime("%Y-%m-%d")
    entry = {
        "order_no": order_no,
        "datetime": timestamp,
        "items": order_list,
        "total": payment_info["total"],
        "paid": payment_info["paid"],
        "change": payment_info["change"],
        "total_str": format_currency(payment_info["total"]),
        "paid_str": format_currency(payment_info["paid"]),
    }
    sales.setdefault(today, []).append(entry)
    save_sales(sales)

def ask_review():
    """Ask for review after order (optional)"""
    print()
    rv = inquirer.select(
        message="Would the customer like to leave a review?",
        choices=[
            Choice("yes", "Yes — Leave a review"),
            Choice("no", "No — Finish"),
        ],
        qmark="",
    ).execute()
    if rv == "yes":
        stars = inquirer.select(
            message="Rate the shop (1-5 stars):",
            choices=[Choice(i, f"{i} ★") for i in range(1, 6)],
            qmark="",
        ).execute()
        comment = inquirer.text(message="Comment (optional):", qmark="").execute()
        review_entry = {
            "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "stars": int(stars),
            "comment": comment,
        }
        revfile = os.path.join(DATA_DIR, "reviews.txt")
        with open(revfile, "a", encoding="utf-8") as f:
            f.write(json.dumps(review_entry, ensure_ascii=False) + "\n")
        print("Thank you for your review!")
        input("Press Enter to return to main menu...")

# ------------------------------
# Main loop
# ------------------------------
def main():
    """Main menu loop"""
    while True:
        choice = show_menu()
        if choice == "order":
            while True:
                order_list = order_page()
                if order_list is None:
                    break
                order_list = add_on_page(order_list)
                conf = confirm_order(order_list)
                if conf is True:
                    payment = payment_page(order_list)
                    if payment is None:
                        print("Payment canceled. Returning to main menu.")
                        input("Press Enter...")
                        break
                    else:
                        order_no = next_order_number()
                        print_bill(order_list, payment, order_no=order_no, save_to_file=True)
                        ask_review()
                        break
                elif conf is False:
                    print("Order canceled.")
                    input("Press Enter...")
                    break
                else:
                    print("Returning to edit order...")
                    continue

        elif choice == "menu":
            view_menu_page()
        elif choice == "sales":
            show_daily_sales()
        elif choice == "exit":
            print("Thank you for visiting Coffee Harmony Shop — Exiting system")
            sys.exit(0)
        else:
            print("Unknown menu option")
            input("Press Enter to return...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExited by user (Ctrl+C). Goodbye!")
