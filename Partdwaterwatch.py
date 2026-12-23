import csv
import json
import os

CONSUMERS_FILE = "consumers.csv"
CONSUMPTION_FILE = "consumption_records.json"
BILLING_FILE = "billing_records.json"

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


def input_consumers():
    n = int(input("How many consumers do you want to enter? ").strip())
    for i in range(n):
        print(f"\nConsumer {i + 1}:")
        cid = input_consumer_id()
        name = input("Enter Name: ").strip()
        address = input("Enter Address: ").strip()
        c_type = input("Enter Consumer Type (Residential/Commercial): ").strip().title()
        consumers[cid] = {
            "name": name,
            "address": address,
            "type": c_type,
        }


def input_consumption_and_billing():
    n = int(input("\nHow many consumption & billing records do you want to enter? ").strip())
    for i in range(n):
        print(f"\nRecord {i + 1}:")
        record_id = input("Enter Record ID: ").strip()
        consumer_id = input_consumer_id()
        month = input("Enter Month (YYYY-MM): ").strip()
        units = float(input("Enter Water Units Used: ").strip())
        amount = float(input("Enter Bill Amount (₹): ").strip())
        paid = input("Is the bill paid? (y/n): ").strip().lower() == "y"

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
            "amount": amount,
            "paid": paid,
        })


# D.1: Save consumer information in CSV
def save_consumers_csv():
    with open(CONSUMERS_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["consumer_id", "name", "address", "type"])
        for cid, info in consumers.items():
            writer.writerow([cid, info["name"], info["address"], info["type"]])
    print(f"\nConsumers saved to {CONSUMERS_FILE}.")



def save_consumption_json():
    with open(CONSUMPTION_FILE, mode="w", encoding="utf-8") as f:
        json.dump(consumption_records, f, indent=4)
    print(f"Consumption records saved to {CONSUMPTION_FILE}.")


def save_billing_json():
    with open(BILLING_FILE, mode="w", encoding="utf-8") as f:
        json.dump(billing_records, f, indent=4)
    print(f"Billing records saved to {BILLING_FILE}.")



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
        print(f"{CONSUMERS_FILE} not found.")

    if os.path.exists(CONSUMPTION_FILE):
        with open(CONSUMPTION_FILE, mode="r", encoding="utf-8") as f:
            consumption_records = json.load(f)
        print(f"Loaded {len(consumption_records)} consumption records from {CONSUMPTION_FILE}.")
    else:
        print(f"{CONSUMPTION_FILE} not found.")

    if os.path.exists(BILLING_FILE):
        with open(BILLING_FILE, mode="r", encoding="utf-8") as f:
            billing_records = json.load(f)
        print(f"Loaded {len(billing_records)} billing records from {BILLING_FILE}.")
    else:
        print(f"{BILLING_FILE} not found.")



def generate_monthly_report():
    month = input("\nEnter Month (YYYY-MM) for report: ").strip()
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
        lines.append(f"{cid:<12} {name:<20} {rec['units']:<10.2f} {amt:<12.2f} {status}")

    lines.append("-" * 60)
    lines.append(f"Total Water Consumed: {total_units:.2f} units")
    lines.append(f"Total Billing Amount: ₹{total_billed:.2f}")

    report_text = "\n".join(lines)
    print("\n" + report_text)

    with open(report_filename, mode="w", encoding="utf-8") as f:
        f.write(report_text + "\n")
    print(f"\nReport saved to {report_filename}.")


if __name__ == "__main__":
    input_consumers()
    input_consumption_and_billing()
    save_consumers_csv()
    save_consumption_json()
    save_billing_json()
    load_all_records()
    generate_monthly_report()
