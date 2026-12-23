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


def parse_numeric_id(value):
    try:
        num = float(value)
        return int(num) if num.is_integer() and "." not in str(value) else num
    except ValueError:
        return None


def input_consumer_id(prompt="Enter Consumer ID (integer or float): "):
    while True:
        raw = input(prompt).strip()
        cid = parse_numeric_id(raw)
        if cid is not None:
            return cid
        print("Invalid input. Consumer ID must be an integer or float.")


# ==============================================================================
# PART A: CONSUMER MANAGEMENT
# ==============================================================================
def register_consumer():
    consumer_id = input_consumer_id()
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
        print(f"{str(cid):<12} {info['name']:<22} {info['type']:<14} {info['address']}")


def search_consumer():
    query = input("Enter Consumer ID or Name to search: ").strip().lower()
    matches = [
        (cid, info)
        for cid, info in consumers.items()
        if query == str(cid).lower() or query in info["name"].lower()
    ]
    if not matches:
        print("No matching consumers found.")
        return
    print("\n--- Search Results ---")
    for cid, info in matches:
        print(f"ID: {cid} | Name: {info['name']} | Type: {info['type']} | Address: {info['address']}")


def update_consumer():
    consumer_id = input_consumer_id("Enter Consumer ID to update: ")
    if consumer_id not in consumers:
        print(f"Error: Consumer ID {consumer_id} not found.")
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
    consumer_id = input_consumer_id("Enter Consumer ID to delete: ")
    if consumer_id not in consumers:
        print(f"Error: Consumer ID {consumer_id} not found.")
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
    if not consumers:
        print("Error: No consumers registered yet. Please register a consumer first (Choice 1).")
        return

    record_id = input("Enter Record ID: ").strip()
    if any(r["record_id"] == record_id for r in consumption_records):
        print("Error: Record ID already exists.")
        return

    while True:
        consumer_id = input_consumer_id()
        if consumer_id in consumers:
            break
        print(f"Error: Consumer ID {consumer_id} not found. Registered IDs: {list(consumers.keys())}")

    month = input("Enter Month (YYYY-MM): ").strip()
    try:
        units = float(input("Enter Water Units Used: ").strip())
        if units < 0:
            raise ValueError
    except ValueError:
        print("Invalid input. Units must be a non-negative number.")
        return

    is_paid = input("Is the bill paid? (y/n): ").strip().lower() == "y"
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
    print(f"Recorded {units} units for Consumer {consumer_id} ({month}). Calculated Bill: ₹{bill_amount:.2f}")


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
        for cid, info in consumers.items():
            writer.writerow([cid, info["name"], info["address"], info["type"]])
    print(f"Consumers saved to {CONSUMERS_FILE}.")


def save_consumption_json():
    with open(CONSUMPTION_FILE, mode="w", encoding="utf-8") as f:
        json.dump(consumption_records, f, indent=4)
    print(f"Consumption records saved to {CONSUMPTION_FILE}.")
    print(json.dumps(consumption_records, indent=4))


def save_billing_json():
    with open(BILLING_FILE, mode="w", encoding="utf-8") as f:
        json.dump(billing_records, f, indent=4)
    print(f"Billing records saved to {BILLING_FILE}.")
    print(json.dumps(billing_records, indent=4))


def load_all_records():
    global consumers, consumption_records, billing_records

    if os.path.exists(CONSUMERS_FILE):
        consumers.clear()
        with open(CONSUMERS_FILE, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                cid = parse_numeric_id(row["consumer_id"])
                if cid is not None:
                    consumers[cid] = {
                        "name": row["name"],
                        "address": row["address"],
                        "type": row["type"],
                    }
        print(f"Loaded {len(consumers)} consumers from {CONSUMERS_FILE}.")
    else:
        print(f"{CONSUMERS_FILE} not found. Starting with empty consumers.")

    if os.path.exists(CONSUMPTION_FILE):
        with open(CONSUMPTION_FILE, mode="r", encoding="utf-8") as f:
            consumption_records = json.load(f)
        print(f"Loaded {len(consumption_records)} consumption records from {CONSUMPTION_FILE}.")
    else:
        print(f"{CONSUMPTION_FILE} not found. Starting with empty consumption records.")

    if os.path.exists(BILLING_FILE):
        with open(BILLING_FILE, mode="r", encoding="utf-8") as f:
            billing_records = json.load(f)
        print(f"Loaded {len(billing_records)} billing records from {BILLING_FILE}.")
    else:
        print(f"{BILLING_FILE} not found. Starting with empty billing records.")


def generate_monthly_report():
    month = input("Enter Month (YYYY-MM) for report: ").strip()
    month_recs = [r for r in consumption_records if r["month"] == month]
    if not month_recs:
        print(f"No records found for {month}.")
        return

    report_filename = f"water_report_{month}.txt"
    total_units = 0.0
    total_billed = 0.0

    lines = [
        f"WaterWatch Monthly Report - {month}",
        "=" * 60,
        f"{'Consumer ID':<12} {'Name':<20} {'Units':<10} {'Bill (₹)':<12} {'Status'}",
        "-" * 60,
    ]
    for rec in month_recs:
        cid = rec["consumer_id"]
        name = consumers[cid]["name"] if cid in consumers else "Unknown"
        bill = next((b for b in billing_records if b["record_id"] == rec["record_id"]), None)
        amt = bill["amount"] if bill else 0.0
        status = "Paid" if (bill and bill["paid"]) else "Pending"
        total_units += rec["units"]
        total_billed += amt
        lines.append(f"{str(cid):<12} {name:<20} {rec['units']:<10.2f} {amt:<12.2f} {status}")

    lines.append("-" * 60)
    lines.append(f"Total Water Consumed: {total_units:.2f} units")
    lines.append(f"Total Billing Amount: ₹{total_billed:.2f}")

    report_text = "\n".join(lines)
    print("\n" + report_text)

    with open(report_filename, mode="w", encoding="utf-8") as f:
        f.write(report_text + "\n")
    print(f"\nReport saved to {report_filename}.")


# ==============================================================================
# PART E: WATER CONSERVATION AND MONITORING
# ==============================================================================
def display_exceeding_consumer_details():
    found = False
    print("\n--- Consumers Exceeding Predefined Usage Limit ---")
    for rec in consumption_records:
        cid = rec["consumer_id"]
        if cid in consumers:
            info = consumers[cid]
            limit = USAGE_LIMITS[info["type"]]
            if rec["units"] > limit:
                found = True
                print(
                    f"ID: {cid} | Name: {info['name']} | Type: {info['type']} | "
                    f"Address: {info['address']} | Month: {rec['month']} | "
                    f"Used: {rec['units']} (Limit: {limit})"
                )
    if not found:
        print("All consumers are within their monthly usage limits.")


def compare_current_vs_previous_month():
    by_consumer = defaultdict(list)
    for rec in consumption_records:
        by_consumer[rec["consumer_id"]].append((rec["month"], rec["units"]))

    print("\n--- Current Month vs Previous Month Comparison ---")
    found = False
    for cid, entries in by_consumer.items():
        if len(entries) >= 2:
            found = True
            entries.sort(key=lambda x: x[0])
            prev_month, prev_units = entries[-2]
            curr_month, curr_units = entries[-1]
            diff = curr_units - prev_units
            name = consumers[cid]["name"] if cid in consumers else "Unknown"
            print(
                f"ID: {cid} ({name}) | {prev_month}: {prev_units:.2f} -> "
                f"{curr_month}: {curr_units:.2f} | Change: {diff:+.2f} units"
            )
    if not found:
        print("Not enough monthly data (need at least 2 months per consumer).")


def identify_significant_reductions(threshold_pct=20.0):
    by_consumer = defaultdict(list)
    for rec in consumption_records:
        by_consumer[rec["consumer_id"]].append((rec["month"], rec["units"]))

    print(f"\n--- Consumers with Significant Reduction (>= {threshold_pct}%) ---")
    found = False
    for cid, entries in by_consumer.items():
        if len(entries) >= 2:
            entries.sort(key=lambda x: x[0])
            prev_month, prev_units = entries[-2]
            curr_month, curr_units = entries[-1]
            if prev_units > 0 and curr_units < prev_units:
                reduction_pct = ((prev_units - curr_units) / prev_units) * 100
                if reduction_pct >= threshold_pct:
                    found = True
                    name = consumers[cid]["name"] if cid in consumers else "Unknown"
                    print(
                        f"ID: {cid} ({name}) | {prev_month}: {prev_units:.2f} -> "
                        f"{curr_month}: {curr_units:.2f} (-{reduction_pct:.1f}%)"
                    )
    if not found:
        print("No significant reductions detected.")


def classify_consumers():
    if not consumption_records:
        print("No consumption records to classify.")
        return

    print("\n--- Consumer Classification by Consumption Category ---")
    for rec in consumption_records:
        cid = rec["consumer_id"]
        if cid not in consumers:
            continue
        info = consumers[cid]
        limit = USAGE_LIMITS[info["type"]]
        ratio = rec["units"] / limit if limit > 0 else 0

        if ratio < 0.5:
            category = "Low"
        elif ratio < 0.8:
            category = "Moderate"
        elif ratio <= 1.0:
            category = "High"
        else:
            category = "Excessive"

        print(
            f"ID: {cid} ({info['name']}) | Month: {rec['month']} | "
            f"Units: {rec['units']:.2f}/{limit:.0f} | Category: {category}"
        )


def conservation_alerts_3_months():
    by_consumer = defaultdict(list)
    for rec in consumption_records:
        by_consumer[rec["consumer_id"]].append((rec["month"], rec["units"]))

    print("\n--- Water Conservation Alerts (3 Consecutive Months Increasing) ---")
    alerts = False
    for cid, entries in by_consumer.items():
        if len(entries) >= 3:
            entries.sort(key=lambda x: x[0])
            for i in range(len(entries) - 2):
                m1, u1 = entries[i]
                m2, u2 = entries[i + 1]
                m3, u3 = entries[i + 2]
                if u1 < u2 < u3:
                    alerts = True
                    name = consumers[cid]["name"] if cid in consumers else "Unknown"
                    print(
                        f"ALERT! ID: {cid} ({name}) -> Continuous increase: "
                        f"{m1} ({u1}) < {m2} ({u2}) < {m3} ({u3})"
                    )
    if not alerts:
        print("No 3-month continuous increase alerts.")


def main():
    load_all_records()

    actions = {
        "1": register_consumer,
        "2": display_all_consumers,
        "3": search_consumer,
        "4": update_consumer,
        "5": delete_consumer,
        "6": display_consumers_by_type,
        "7": record_consumption,
        "8": update_consumption_record,
        "9": identify_exceeding_usage,
        "10": display_consumption_history,
        "11": calculate_pending_bills,
        "12": top_3_consumers,
        "13": total_water_consumption,
        "14": month_with_max_consumption,
        "15": average_consumption_per_consumer,
        "16": unusual_usage_increases,
        "17": total_billing_revenue,
        "18": save_consumers_csv,
        "19": save_consumption_json,
        "20": save_billing_json,
        "21": load_all_records,
        "22": generate_monthly_report,
        "23": display_exceeding_consumer_details,
        "24": compare_current_vs_previous_month,
        "25": identify_significant_reductions,
        "26": classify_consumers,
        "27": conservation_alerts_3_months,
    }

    while True:
        print("\n" + "=" * 58)
        print("   WaterWatch - Water Consumption & Monitoring System")
        print("=" * 58)
        print("--- PART A: Consumer Management ---")
        print(" 1. Register Consumer")
        print(" 2. Display All Consumers")
        print(" 3. Search Consumer (ID/Name)")
        print(" 4. Update Consumer")
        print(" 5. Delete Consumer")
        print(" 6. Display Residential & Commercial Separately")
        print("--- PART B: Water Usage Management ---")
        print(" 7. Record Water Consumption & Calculate Bill")
        print(" 8. Update Consumption Record")
        print(" 9. Identify Records Exceeding Monthly Limit")
        print("10. Display Monthly Consumption History")
        print("11. Calculate Pending Bill Amounts")
        print("--- PART C: Water Analytics ---")
        print("12. Top 3 Highest Water Consumers")
        print("13. Total Water Consumption")
        print("14. Month with Maximum Consumption")
        print("15. Average Consumption per Consumer")
        print("16. Unusual Usage Increases")
        print("17. Total Billing Revenue")
        print("--- PART D: Reports & Data Management ---")
        print("18. Save Consumer Information (CSV)")
        print("19. Store Consumption Records (JSON)")
        print("20. Maintain Monthly Billing Records (JSON)")
        print("21. Load Previous Records")
        print("22. Generate Monthly Report")
        print("--- PART E: Water Conservation & Monitoring ---")
        print("23. Display Consumers Exceeding Usage Limit")
        print("24. Compare Current vs Previous Month")
        print("25. Identify Significant Reductions")
        print("26. Classify Consumers (Low/Moderate/High/Excessive)")
        print("27. 3-Month Continuous Increase Alerts")
        print(" 0. Save & Exit")
        print("=" * 58)

        choice = input("Enter choice (0-27): ").strip()

        if choice == "0":
            save_consumers_csv()
            save_consumption_json()
            save_billing_json()
            print("Exiting WaterWatch. Goodbye!")
            break
        elif choice in actions:
            actions[choice]()
        else:
            print("Invalid choice. Please enter a number from 0 to 27.")


if __name__ == "__main__":
    main()
