Python 3.10.5 (tags/v3.10.5:f377153, Jun  6 2022, 16:14:13) [MSC v.1929 64 bit (AMD64)] on win32
Type "help", "copyright", "credits" or "license()" for more information.
import csv
import json
import os
from collections import defaultdict

CONSUMERS_FILE = "consumers.csv"
CONSUMPTION_FILE = "consumption_records.json"
BILLING_FILE = "billing_records.json"

RATES = {
    "Residential": 5.0,
    "Commercial": 10.0,
}

USAGE_LIMITS = {
    "Residential": 100.0,
    "Commercial": 500.0,
}

consumers = {}
consumption_records = []
billing_records = []


# ==============================================================================
# PART A: CONSUMER MANAGEMENT
# ==============================================================================
def register_consumer():
    consumer_id = input("Enter Consumer ID: ").strip()
    if consumer_id in consumers:
        print("Error: Consumer ID already exists.")
        return

    name = input("Enter Name: ").strip()
    address = input("Enter Address: ").strip()
    c_type = input("Enter Consumer Type (Residential/Commercial): ").strip().title()
    if c_type not in RATES:
        print("Invalid Consumer Type. Must be 'Residential' or 'Commercial'.")
        return

    consumers[consumer_id] = {
        "name": name,
        "address": address,
        "type": c_type,
    }
    print(f"Consumer '{name}' (ID: {consumer_id}) registered successfully.")


def display_all_consumers():
    if not consumers:
        print("No consumers registered yet.")
        return
    print("\n--- All Registered Consumers ---")
    print(f"{'ID':<12} {'Name':<22} {'Type':<14} {'Address'}")
    print("-" * 70)
    for cid, info in consumers.items():
        print(f"{cid:<12} {info['name']:<22} {info['type']:<14} {info['address']}")


def search_consumer():
    query = input("Enter Consumer ID or Name to search: ").strip().lower()
    matches = [
        (cid, info)
        for cid, info in consumers.items()
        if query == cid.lower() or query in info["name"].lower()
    ]
    if not matches:
        print("No matching consumers found.")
        return
    print("\n--- Search Results ---")
    for cid, info in matches:
        print(f"ID: {cid} | Name: {info['name']} | Type: {info['type']} | Address: {info['address']}")


def update_consumer():
    consumer_id = input("Enter Consumer ID to update: ").strip()
    if consumer_id not in consumers:
        print("Error: Consumer ID not found.")
        return

    info = consumers[consumer_id]
    print("Leave blank to keep current value.")
    new_name = input(f"New Name ({info['name']}): ").strip()
    new_address = input(f"New Address ({info['address']}): ").strip()
    new_type = input(f"New Type ({info['type']}): ").strip().title()

    if new_name:
        info["name"] = new_name
    if new_address:
        info["address"] = new_address
    if new_type:
        if new_type in RATES:
            info["type"] = new_type
        else:
            print("Invalid Consumer Type. Keeping previous value.")

    print(f"Consumer '{consumer_id}' updated successfully.")


def delete_consumer():
    consumer_id = input("Enter Consumer ID to delete: ").strip()
    if consumer_id not in consumers:
        print("Error: Consumer ID not found.")
        return
    del consumers[consumer_id]
    print(f"Consumer '{consumer_id}' deleted successfully.")


def display_consumers_by_type():
    residential = [(cid, info) for cid, info in consumers.items() if info["type"] == "Residential"]
    commercial = [(cid, info) for cid, info in consumers.items() if info["type"] == "Commercial"]

    print("\n--- Residential Consumers ---")
    if residential:
        for cid, info in residential:
            print(f"ID: {cid} | Name: {info['name']} | Address: {info['address']}")
    else:
        print("None.")

    print("\n--- Commercial Consumers ---")
    if commercial:
        for cid, info in commercial:
            print(f"ID: {cid} | Name: {info['name']} | Address: {info['address']}")
    else:
        print("None.")


# ==============================================================================
# PART B: WATER USAGE MANAGEMENT
# ==============================================================================
def calculate_bill_amount(consumer_id, units):
    c_type = consumers[consumer_id]["type"]
    rate = RATES[c_type]
    limit = USAGE_LIMITS[c_type]

    if units <= limit:
        return round(units * rate, 2)
    extra_units = units - limit
    return round((limit * rate) + (extra_units * rate * 1.2), 2)


def record_consumption():
    record_id = input("Enter Record ID: ").strip()
    if any(r["record_id"] == record_id for r in consumption_records):
        print("Error: Record ID already exists.")
        return

    consumer_id = input("Enter Consumer ID: ").strip()
    if consumer_id not in consumers:
        print("Error: Consumer ID not found. Register the consumer first.")
        return

    month = input("Enter Month (YYYY-MM): ").strip()
    try:
        units = float(input("Enter Water Units Used: ").strip())
        if units < 0:
            raise ValueError
    except ValueError:
        print("Invalid input. Units must be a non-negative number.")
        return

    paid_input = input("Is the bill paid? (y/n): ").strip().lower()
    is_paid = paid_input == "y"

    bill_amount = calculate_bill_amount(consumer_id, units)

    consumption_records.append({
        "record_id": record_id,
        "consumer_id": consumer_id,
        "month": month,
        "units": units,
    })
    billing_records.append({
        "record_id": record_id,
        "consumer_id": consumer_id,
        "month": month,
        "amount": bill_amount,
        "paid": is_paid,
    })
    print(f"Recorded {units} units for {consumer_id} ({month}). Calculated Bill: ₹{bill_amount:.2f}")


def update_consumption_record():
    record_id = input("Enter Record ID to update: ").strip()
    rec = next((r for r in consumption_records if r["record_id"] == record_id), None)
    if not rec:
        print("Error: Record ID not found.")
        return

    print(f"Current -> Month: {rec['month']}, Units: {rec['units']}")
    new_month = input("New Month (YYYY-MM, leave blank to keep): ").strip()
    new_units_str = input("New Water Units Used (leave blank to keep): ").strip()

    if new_month:
        rec["month"] = new_month
    if new_units_str:
        try:
            new_units = float(new_units_str)
            if new_units < 0:
                raise ValueError
            rec["units"] = new_units
        except ValueError:
            print("Invalid units value. Keeping previous value.")

    bill = next((b for b in billing_records if b["record_id"] == record_id), None)
    if bill and rec["consumer_id"] in consumers:
        bill["month"] = rec["month"]
        bill["amount"] = calculate_bill_amount(rec["consumer_id"], rec["units"])
        paid_input = input(f"Update payment status? Currently {'Paid' if bill['paid'] else 'Pending'} (y/n/skip): ").strip().lower()
        if paid_input == "y":
            bill["paid"] = True
        elif paid_input == "n":
            bill["paid"] = False

    print(f"Record '{record_id}' updated successfully.")


def identify_exceeding_usage():
    found = False
    print("\n--- Records Exceeding Monthly Usage Limits ---")
    for rec in consumption_records:
        cid = rec["consumer_id"]
        if cid in consumers:
            c_type = consumers[cid]["type"]
            limit = USAGE_LIMITS[c_type]
            if rec["units"] > limit:
                found = True
                print(
                    f"Record: {rec['record_id']} | ID: {cid} ({consumers[cid]['name']}) | "
                    f"Month: {rec['month']} | Used: {rec['units']} | Limit: {limit}"
                )
    if not found:
        print("No consumers exceeded their monthly limits.")


def display_consumption_history():
    if not consumption_records:
        print("No consumption history available.")
        return
    print("\n--- Monthly Consumption History ---")
    sorted_recs = sorted(consumption_records, key=lambda r: (r["month"], r["consumer_id"]))
    for rec in sorted_recs:
        name = consumers[rec["consumer_id"]]["name"] if rec["consumer_id"] in consumers else "Unknown"
        print(f"Month: {rec['month']} | Record: {rec['record_id']} | ID: {rec['consumer_id']} ({name}) | Units: {rec['units']}")


def calculate_pending_bills():
    pending_by_consumer = defaultdict(float)
    total_pending = 0.0
    for bill in billing_records:
        if not bill["paid"]:
            pending_by_consumer[bill["consumer_id"]] += bill["amount"]
            total_pending += bill["amount"]

    print("\n--- Pending Bill Amounts ---")
    if not pending_by_consumer:
        print("All bills are paid! Pending amount: ₹0.00")
        return
    for cid, amt in pending_by_consumer.items():
        name = consumers[cid]["name"] if cid in consumers else "Unknown"
        print(f"ID: {cid} ({name}) -> Pending: ₹{amt:.2f}")
    print(f"Total Pending Bills: ₹{total_pending:.2f}")


# ==============================================================================
# PART C: WATER ANALYTICS
# ==============================================================================
def top_3_consumers():
    totals = defaultdict(float)
    for rec in consumption_records:
        totals[rec["consumer_id"]] += rec["units"]

    top_list = sorted(totals.items(), key=lambda x: x[1], reverse=True)[:3]
    print("\n--- Top 3 Highest Water Consumers ---")
    if not top_list:
        print("No consumption data available.")
        return
    for rank, (cid, units) in enumerate(top_list, start=1):
        name = consumers[cid]["name"] if cid in consumers else "Unknown"
        print(f"{rank}. {cid} ({name}) - {units:.2f} units")


def total_water_consumption():
    total = sum(r["units"] for r in consumption_records)
    print(f"\nTotal Water Consumption: {total:.2f} units")


def month_with_max_consumption():
    monthly_totals = defaultdict(float)
    for rec in consumption_records:
        monthly_totals[rec["month"]] += rec["units"]

    if not monthly_totals:
        print("No consumption data available.")
        return
    max_month, max_units = max(monthly_totals.items(), key=lambda x: x[1])
    print(f"\nMonth with Maximum Consumption: {max_month} ({max_units:.2f} units)")


def average_consumption_per_consumer():
    if not consumption_records:
        print("No consumption data available.")
        return
    totals = defaultdict(float)
    for rec in consumption_records:
        totals[rec["consumer_id"]] += rec["units"]
    avg = sum(totals.values()) / len(totals)
    print(f"\nAverage Total Consumption per Active Consumer: {avg:.2f} units")


def unusual_usage_increases(threshold_pct=25.0):
    by_consumer = defaultdict(list)
    for rec in consumption_records:
        by_consumer[rec["consumer_id"]].append((rec["month"], rec["units"]))

    found = False
    print(f"\n--- Consumers with Unusual Usage Increases (>= {threshold_pct}%) ---")
    for cid, entries in by_consumer.items():
        entries.sort(key=lambda x: x[0])
        for i in range(1, len(entries)):
            prev_month, prev_units = entries[i - 1]
            curr_month, curr_units = entries[i]
            if prev_units > 0:
                pct_increase = ((curr_units - prev_units) / prev_units) * 100
                if pct_increase >= threshold_pct:
                    found = True
                    name = consumers[cid]["name"] if cid in consumers else "Unknown"
                    print(
                        f"ID: {cid} ({name}) | {prev_month}: {prev_units} -> "
                        f"{curr_month}: {curr_units} (+{pct_increase:.1f}%)"
                    )
    if not found:
        print("No unusual usage increases detected.")


def total_billing_revenue():
    total_billed = sum(b["amount"] for b in billing_records)
    total_collected = sum(b["amount"] for b in billing_records if b["paid"])
    print(f"\nTotal Billing Revenue (Billed): ₹{total_billed:.2f}")
    print(f"Total Revenue Collected (Paid): ₹{total_collected:.2f}")


# ==============================================================================
# PART D: REPORTS AND DATA MANAGEMENT
# ==============================================================================
def save_consumers_csv():
    with open(CONSUMERS_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["consumer_id", "name", "address", "type"])
        for cid, info
