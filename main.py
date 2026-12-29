"""
Electricity Billing System - main.py

Student: Vatsal Sharma
Roll No.: 26UCES0315
Project: Electricity Billing System (OOP Project, 2026-27)

This is the simple console menu program.
All classes and calculations are in logic.py; this file only
takes input from the user and shows the output.

Run it with:
    python3 main.py
"""

from logic import BillingOffice, CommercialConsumer, Consumer


def print_bill(bill):
    """Print one bill in a clear format."""
    print("\n----- Electricity Bill -----")
    print(f"Consumer ID   : {bill['consumer_id']}")
    print(f"Name          : {bill['name']}")
    print(f"Type          : {bill['consumer_type']}")
    print(f"Units         : {bill['units']:.2f}")
    print(f"Energy charge : Rs. {bill['energy_charge']:.2f}")
    print(f"Fixed charge  : Rs. {bill['fixed_charge']:.2f}")
    print(f"Total bill    : Rs. {bill['total_bill']:.2f}")
    print("----------------------------")


def add_consumer(office):
    """Menu option 1: add a domestic or commercial consumer."""
    print("\nConsumer type:")
    print("1. Domestic")
    print("2. Commercial")
    choice = input("Enter your choice (1/2): ").strip()

    if choice not in ("1", "2"):
        print("Invalid choice. Please enter 1 or 2.")
        return

    consumer_id = input("Enter consumer ID: ").strip()
    name = input("Enter consumer name: ").strip()
    address = input("Enter address (optional): ").strip()

    if choice == "2":
        business_name = input("Enter business name (optional): ").strip()
        consumer = CommercialConsumer(
            consumer_id, name, address, business_name
        )
    else:
        consumer = Consumer(consumer_id, name, address)

    office.add_consumer(consumer)
    print(f"{consumer.consumer_type} consumer added successfully.")


def enter_units(office):
    """Menu option 2: enter the units consumed by a consumer."""
    consumer_id = input("Enter consumer ID: ").strip()
    units_text = input("Enter units consumed: ").strip()

    # Wrong input like "abc" is converted into a clear error message,
    # which is caught in main() so the program does not crash.
    try:
        units = float(units_text)
    except ValueError:
        raise ValueError("Units must be a number.")

    consumer = office.enter_units(consumer_id, units)
    print(
        f"Units updated for {consumer.name} "
        f"({consumer.consumer_id}): {consumer.units:.2f}"
    )


def calculate_bill(office):
    """Menu option 3: calculate and show one consumer's slab bill."""
    consumer_id = input("Enter consumer ID: ").strip()
    bill = office.calculate_bill(consumer_id)
    print_bill(bill)


def view_bills(office):
    """Menu option 4: show bills of all consumers."""
    bills = office.view_bills()

    if not bills:
        print("\nNo consumers found. Please add a consumer first.")
        return

    print("\n----- All Bills -----")
    for bill in bills:
        print(
            f"{bill['consumer_id']} | {bill['name']} | "
            f"{bill['consumer_type']} | "
            f"Units: {bill['units']:.2f} | "
            f"Total bill: Rs. {bill['total_bill']:.2f}"
        )


def show_menu():
    """Show the main console menu."""
    print("\n===== Electricity Billing System =====")
    print("1. Add consumer")
    print("2. Enter units")
    print("3. Calculate slab bill")
    print("4. View bills")
    print("5. Exit")


def main():
    """Run the console menu until the user chooses Exit."""
    office = BillingOffice()

    while True:
        show_menu()
        choice = input("Enter your choice (1-5): ").strip()

        try:
            if choice == "1":
                add_consumer(office)
            elif choice == "2":
                enter_units(office)
            elif choice == "3":
                calculate_bill(office)
            elif choice == "4":
                view_bills(office)
            elif choice == "5":
                print("Thank you. Goodbye!")
                break
            else:
                print("Invalid choice. Please enter a number from 1 to 5.")

        except ValueError as error:
            # Wrong input (empty ID, duplicate ID, negative units,
            # non-numeric units, unknown ID, etc.) shows a message
            # instead of crashing the program.
            print(f"Error: {error}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram closed.")
