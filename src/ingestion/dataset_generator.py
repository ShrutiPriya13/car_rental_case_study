# """
# Dataset Generator Module
# Developer 1 - Responsible for generating realistic messy car rental data.

# Generates ~2000 records with intentional data quality issues including:
# - Mixed timestamp formats and invalid timestamps
# - Inconsistent Vehicle IDs, city names, payment methods
# - Odometer values with units, fuel levels in mixed formats
# - Rate values with currency symbols
# - Duplicate reservations and mileage inconsistencies
# """

# import csv
# import os
# import random
# from datetime import datetime, timedelta


# VEHICLE_IDS_CLEAN = [f"CAR-{str(i).zfill(2)}" for i in range(1, 31)]

# VEHICLE_ID_VARIANTS = {
#     "clean": lambda vid: vid,
#     "lowercase": lambda vid: vid.lower(),
#     "extra_space_leading": lambda vid: f"  {vid}",
#     "extra_space_trailing": lambda vid: f"{vid}  ",
#     "extra_space_both": lambda vid: f"  {vid}  ",
#     "mixed_case": lambda vid: vid[0:4] + vid[4:].lower(),
# }

# CITIES_CLEAN = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Kolkata"]
# CITY_VARIANTS = {
#     "Bengaluru": ["Bengaluru", "blr", "bangalore", "BENGALURU", "Bangalore"],
#     "Mumbai": ["Mumbai", "mumbai", "MUMBAI"],
#     "Delhi": ["Delhi", "delhi", "DELHI"],
#     "Hyderabad": ["Hyderabad", "hyderabad", "HYD"],
#     "Chennai": ["Chennai", "chennai", "CHENNAI"],
#     "Kolkata": ["Kolkata", "kolkata", "KOLKATA"],
# }

# PAYMENT_METHODS_CLEAN = ["UPI", "CARD", "CASH", "WALLET"]
# PAYMENT_VARIANTS = {
#     "UPI": ["UPI", "upi", "Upi"],
#     "CARD": ["CARD", "card", "Card"],
#     "CASH": ["CASH", "cash", "Cash"],
#     "WALLET": ["WALLET", "wallet", "Wallet"],
# }

# TIMESTAMP_FORMATS = [
#     "%Y/%m/%d %H:%M",
#     "%Y-%m-%d %H:%M",
#     "%d-%m-%Y %H:%M",
#     "%Y-%m-%d %H:%M:%S",
#     "%d/%m/%Y %H:%M",
# ]

# RATE_TEMPLATES = [
#     lambda r: f"₹{r:,}/day",
#     lambda r: f"{r}/day",
#     lambda r: f"₹{r}/day",
#     lambda r: str(r),
#     lambda r: f"₹ {r:,} /day",
# ]

# FUEL_TEMPLATES = [
#     lambda f: f"{int(f * 100)}%",
#     lambda f: f"{f:.2f}",
#     lambda f: f"{int(f * 100)} %",
#     lambda f: f"{f:.1f}",
# ]

# ODO_TEMPLATES = [
#     lambda o: f"{o:,} km",
#     lambda o: str(o),
#     lambda o: f"{o:,}km",
#     lambda o: f"{o} km",
# ]


# def _random_timestamp(base_date, max_offset_days=90):
#     """Generate a random timestamp within max_offset_days from base_date."""
#     offset = timedelta(
#         days=random.randint(0, max_offset_days),
#         hours=random.randint(0, 23),
#         minutes=random.randint(0, 59),
#     )
#     return base_date + offset


# def _format_timestamp(dt, make_invalid=False):
#     """Format a datetime using a random format, optionally making it invalid."""
#     fmt = random.choice(TIMESTAMP_FORMATS)
#     ts_str = dt.strftime(fmt)
#     if make_invalid:
#         # Replace minutes with an invalid value (60-99)
#         invalid_min = random.randint(60, 99)
#         parts = ts_str.rsplit(":", 1)
#         if len(parts) == 2:
#             ts_str = f"{parts[0]}:{invalid_min}"
#     return ts_str


# def _format_odo(value):
#     """Format odometer value with random template."""
#     return random.choice(ODO_TEMPLATES)(value)


# def _format_fuel(value):
#     """Format fuel level with random template."""
#     return random.choice(FUEL_TEMPLATES)(value)


# def _format_rate(value):
#     """Format rate with random template."""
#     return random.choice(RATE_TEMPLATES)(value)


# def _format_vehicle_id(vid):
#     """Apply a random formatting variant to Vehicle ID."""
#     variant = random.choice(list(VEHICLE_ID_VARIANTS.values()))
#     return variant(vid)


# def _random_city():
#     """Pick a random city with random variant."""
#     city = random.choice(CITIES_CLEAN)
#     return random.choice(CITY_VARIANTS[city])


# def _random_payment():
#     """Pick a random payment method with random variant."""
#     method = random.choice(PAYMENT_METHODS_CLEAN)
#     return random.choice(PAYMENT_VARIANTS[method])


# def generate_dataset(output_path, num_records=2000, seed=42):
#     """
#     Generate a messy car rental dataset and save as CSV.

#     Args:
#         output_path: Path to save the CSV file.
#         num_records: Number of records to generate (~2000).
#         seed: Random seed for reproducibility.

#     Returns:
#         int: Number of records generated.
#     """
#     random.seed(seed)
#     base_date = datetime(2026, 1, 1)

#     records = []
#     reservation_counter = 1

#     for _ in range(num_records):
#         res_id = f"RES-{str(reservation_counter).zfill(5)}"
#         reservation_counter += 1

#         vehicle_id = _format_vehicle_id(random.choice(VEHICLE_IDS_CLEAN))
#         city = _random_city()
#         payment = _random_payment()

#         # Pickup and return timestamps
#         pickup_dt = _random_timestamp(base_date)
#         rental_hours = random.randint(2, 240)
#         return_dt = pickup_dt + timedelta(hours=rental_hours)

#         # ~8% chance of invalid timestamp
#         make_pickup_invalid = random.random() < 0.04
#         make_return_invalid = random.random() < 0.04
#         pickup_ts = _format_timestamp(pickup_dt, make_invalid=make_pickup_invalid)
#         return_ts = _format_timestamp(return_dt, make_invalid=make_return_invalid)

#         # Odometer values
#         odo_start = random.randint(5000, 120000)
#         distance = random.randint(10, 2000)

#         # ~5% chance of negative mileage (Odo_End < Odo_Start)
#         if random.random() < 0.05:
#             odo_end = odo_start - random.randint(10, 500)
#         else:
#             odo_end = odo_start + distance

#         odo_start_str = _format_odo(odo_start)
#         odo_end_str = _format_odo(odo_end)

#         # Fuel level
#         fuel = round(random.uniform(0.05, 1.0), 2)
#         # ~3% chance of out-of-range fuel
#         if random.random() < 0.03:
#             fuel = round(random.uniform(1.1, 2.5), 2)
#         fuel_str = _format_fuel(fuel)

#         # Rate
#         rate = random.choice([800, 1000, 1200, 1500, 1800, 2000, 2500, 3000, 3500])
#         rate_str = _format_rate(rate)

#         records.append({
#             "Reservation_ID": res_id,
#             "Vehicle_ID": vehicle_id,
#             "Pickup_TS": pickup_ts,
#             "Return_TS": return_ts,
#             "Odo_Start": odo_start_str,
#             "Odo_End": odo_end_str,
#             "Fuel_Level": fuel_str,
#             "Rate": rate_str,
#             "City": city,
#             "Payment": payment,
#         })

#     # Insert ~80 duplicate records (same Reservation_ID)
#     num_duplicates = 80
#     for i in range(num_duplicates):
#         original = records[random.randint(0, len(records) - 1)].copy()
#         records.append(original)

#     # Shuffle
#     random.shuffle(records)

#     # Write CSV
#     os.makedirs(os.path.dirname(output_path), exist_ok=True)
#     fieldnames = [
#         "Reservation_ID", "Vehicle_ID", "Pickup_TS", "Return_TS",
#         "Odo_Start", "Odo_End", "Fuel_Level", "Rate", "City", "Payment"
#     ]
#     with open(output_path, "w", newline="", encoding="utf-8") as f:
#         writer = csv.DictWriter(f, fieldnames=fieldnames)
#         writer.writeheader()
#         writer.writerows(records)

#     return len(records)


# if __name__ == "__main__":
#     count = generate_dataset("../../data/raw/car_rental_raw.csv")
#     print(f"Generated {count} records.")



"""
Dataset Generator Wrapper
-------------------------

This module preserves the original pipeline interface so that
existing code calling `generate_dataset()` continues to work.

Internally it calls the advanced generator which produces
multiple raw datasets and merges them into car_rental_raw.csv.
"""

import os
from src.ingestion.generator import generate_all


def generate_dataset(output_path, num_records=2000, seed=42):
    """
    Wrapper used by the pipeline.

    Args:
        output_path (str): Output CSV path expected by pipeline
        num_records (int): number of records (not used internally)
        seed (int): random seed (handled in generator)

    Returns:
        int: number of records generated
    """

    # generator creates all datasets and merged raw dataset
    count = generate_all()

    # ensure folder exists (pipeline safety)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    return count


if __name__ == "__main__":
    path = "../../data/raw/car_rental_raw.csv"
    count = generate_dataset(path)
    print(f"Generated {count} records")