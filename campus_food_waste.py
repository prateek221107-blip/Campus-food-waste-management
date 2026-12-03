"""
Campus Food Waste Management System
Course: Computational Thinking and Programming (2026CSAE100)
Team:
- Rudransh Garg (S26CSEU0236)
- Atharv Pandey (S26CSEU0248)
- Sarvang Pratap Singh (S26CSEU0251)
- Prateek Kumar Singh (S26CSEU0249)

Run: python campus_food_waste.py
Data is stored in food_waste.csv in the same folder.
"""

import csv
import os
from datetime import datetime
from collections import defaultdict

FILE_NAME = "food_waste.csv"
FIELDS = ["record_id", "date", "food_item", "prepared", "leftover"]


def setup_file():
    """Create the CSV file with headings if it does not exist."""
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()


def load_records():
    """Read and return all saved records from the CSV file."""
    setup_file()
    with open(FILE_NAME, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def save_records(records):
    """Rewrite the CSV file with the supplied records."""
    with open(FILE_NAME, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)


def valid_date(date_text):
    """Check that the date follows YYYY-MM-DD format and is a real date."""
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def get_non_empty(prompt):
    """Ask until the user enters non-empty text."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be blank. Please try again.")


def get_quantity(prompt, allow_zero=True):
    """Read a valid non-negative quantity."""
    while True:
        try:
            value = float(input(prompt))
            if value < 0 or (not allow_zero and value == 0):
                print("Enter a valid positive quantity.")
            else:
                return value
        except ValueError:
            print("Invalid input. Please enter a number.")


def get_date(prompt="Date (YYYY-MM-DD): "):
    """Ask for a valid calendar date."""
    while True:
        value = input(prompt).strip()
        if valid_date(value):
            return value
        print("Invalid date. Use the format YYYY-MM-DD.")


def next_record_id(records):
    """Generate the next numeric record ID."""
    ids = [int(row["record_id"]) for row in records if row["record_id"].isdigit()]
    return str(max(ids, default=0) + 1)


def add_record():
    """Collect, validate and save one food-waste record."""
    records = load_records()
    record_id = next_record_id(records)
    date = get_date()
    food_item = get_non_empty("Food item: ").title()
    prepared = get_quantity("Quantity prepared: ", allow_zero=False)
    leftover = get_quantity("Quantity left over: ")

    if leftover > prepared:
        print("Error: leftover quantity cannot exceed prepared quantity.")
        print("Record was not saved. Please add it again with valid quantities.")
        return

    records.append({
        "record_id": record_id,
        "date": date,
        "food_item": food_item,
        "prepared": str(prepared),
        "leftover": str(leftover)
    })
    save_records(records)
    print("Record saved successfully. Record ID:", record_id)


def display_records(records):
    """Display records in a readable table-like format."""
    if not records:
        print("No records found.")
        return

    print("-" * 76)
    print(f"{'ID':<5} {'DATE':<13} {'FOOD ITEM':<22} {'PREPARED':>12} {'LEFTOVER':>12}")
    print("-" * 76)
    for row in records:
        print(f"{row['record_id']:<5} {row['date']:<13} "
              f"{row['food_item']:<22} {float(row['prepared']):>12.2f} "
              f"{float(row['leftover']):>12.2f}")
    print("-" * 76)


def view_records():
    """Show all saved records."""
    display_records(load_records())


def search_records():
    """Search records by food item name (partial match allowed)."""
    records = load_records()
    keyword = get_non_empty("Enter food item to search: ").lower()
    matches = [row for row in records if keyword in row["food_item"].lower()]
    display_records(matches)


def update_record():
    """Update the quantities or food item of an existing record."""
    records = load_records()
    record_id = get_non_empty("Enter record ID to update: ")
    for row in records:
        if row["record_id"] == record_id:
            print("Current record:")
            display_records([row])
            new_item = input("New food item (press Enter to keep current): ").strip()
            new_prepared_text = input("New prepared quantity (Enter to keep current): ").strip()
            new_leftover_text = input("New leftover quantity (Enter to keep current): ").strip()

            prepared = float(row["prepared"])
            leftover = float(row["leftover"])
            if new_prepared_text:
                try:
                    prepared = float(new_prepared_text)
                except ValueError:
                    print("Invalid prepared quantity. Update cancelled.")
                    return
            if new_leftover_text:
                try:
                    leftover = float(new_leftover_text)
                except ValueError:
                    print("Invalid leftover quantity. Update cancelled.")
                    return

            if prepared <= 0 or leftover < 0 or leftover > prepared:
                print("Invalid quantities. Update cancelled.")
                return
            if new_item:
                row["food_item"] = new_item.title()
            row["prepared"] = str(prepared)
            row["leftover"] = str(leftover)
            save_records(records)
            print("Record updated successfully.")
            return
    print("Record ID not found.")


def delete_record():
    """Delete a record using its unique ID."""
    records = load_records()
    record_id = get_non_empty("Enter record ID to delete: ")
    updated = [row for row in records if row["record_id"] != record_id]
    if len(updated) == len(records):
        print("Record ID not found.")
        return
    confirm = input("Are you sure you want to delete this record? (y/n): ").strip().lower()
    if confirm == "y":
        save_records(updated)
        print("Record deleted successfully.")
    else:
        print("Delete cancelled.")


def analyze_waste():
    """Calculate overall and food-wise waste, rank items and suggest action."""
    records = load_records()
    if not records:
        print("No data available. Add records first.")
        return

    total_prepared = 0.0
    total_leftover = 0.0
    item_totals = defaultdict(lambda: [0.0, 0.0])
    date_totals = defaultdict(lambda: [0.0, 0.0])

    for row in records:
        prepared = float(row["prepared"])
        leftover = float(row["leftover"])
        item = row["food_item"]
        date = row["date"]
        total_prepared += prepared
        total_leftover += leftover
        item_totals[item][0] += prepared
        item_totals[item][1] += leftover
        date_totals[date][0] += prepared
        date_totals[date][1] += leftover

    overall_percent = (total_leftover / total_prepared) * 100 if total_prepared else 0
    print("\n========== OVERALL WASTE SUMMARY ==========")
    print(f"Total quantity prepared : {total_prepared:.2f}")
    print(f"Total quantity leftover : {total_leftover:.2f}")
    print(f"Overall waste percentage: {overall_percent:.2f}%")

    print("\n========== FOOD-WISE WASTE RANKING ==========")
    ranking = sorted(item_totals.items(),
                     key=lambda entry: entry[1][1], reverse=True)
    for rank, (item, values) in enumerate(ranking, start=1):
        prepared, leftover = values
        percentage = (leftover / prepared) * 100 if prepared else 0
        print(f"{rank}. {item}: {leftover:.2f} leftover "
              f"({percentage:.2f}% of prepared quantity)")
        if percentage >= 30:
            print("   Suggestion: Review demand and consider preparing a smaller quantity.")
        elif percentage > 0:
            print("   Suggestion: Monitor this item and compare with future records.")
        else:
            print("   Suggestion: No leftover recorded for this item.")

    print("\n========== DATE-WISE SUMMARY ==========")
    for date in sorted(date_totals):
        prepared, leftover = date_totals[date]
        percent = (leftover / prepared) * 100 if prepared else 0
        print(f"{date}: {leftover:.2f}/{prepared:.2f} leftover "
              f"({percent:.2f}%)")


def show_menu():
    print("\n" + "=" * 48)
    print(" CAMPUS FOOD WASTE MANAGEMENT SYSTEM")
    print("=" * 48)
    print("1. Add food-waste record")
    print("2. View all records")
    print("3. Search records by food item")
    print("4. Update a record")
    print("5. Delete a record")
    print("6. Analyze waste and view suggestions")
    print("7. Exit")


def main():
    setup_file()
    while True:
        show_menu()
        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            add_record()
        elif choice == "2":
            view_records()
        elif choice == "3":
            search_records()
        elif choice == "4":
            update_record()
        elif choice == "5":
            delete_record()
        elif choice == "6":
            analyze_waste()
        elif choice == "7":
            print("Thank you for using the system. Goodbye!")
            break
        else:
            print("Invalid choice. Please select a number from 1 to 7.")


if __name__ == "__main__":
    main()
