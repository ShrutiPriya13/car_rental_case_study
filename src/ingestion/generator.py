# """
# Advanced Car Rental Dataset Generator
# -------------------------------------

# Generates messy rental data covering 20 cleaning scenarios.

# Columns (21):
# Reservation_ID
# Vehicle_ID
# Pickup_TS
# Return_TS
# Odo_Start
# Odo_End
# Fuel_Level
# Rate
# City
# Payment
# Driver_License
# Promo_Code
# GPS_Lat
# GPS_Lon
# Max_Speed_kmh
# Harsh_Events
# Notes
# Customer_Feedback
# Rate_Plan
# GST_Amount
# Total_Amount
# """

# import csv
# import random
# from datetime import datetime, timedelta


# # -----------------------------
# # CONSTANTS
# # -----------------------------

# VEHICLES = [f"CAR-{str(i).zfill(2)}" for i in range(1, 31)]

# CITIES = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Kolkata"]

# CITY_VARIANTS = {
#     "Bengaluru": ["Bengaluru", "blr", "Bangalore"],
#     "Mumbai": ["Mumbai", "mumbai"],
#     "Delhi": ["Delhi", "delhi"],
#     "Hyderabad": ["Hyderabad", "HYD"],
#     "Chennai": ["Chennai", "CHENNAI"],
#     "Kolkata": ["Kolkata", "kolkata"],
# }

# PAYMENTS = ["UPI", "CARD", "CASH", "WALLET"]

# PROMOS_VALID = ["SAVE10", "DISC15", "FLAT100"]
# PROMOS_INVALID = ["BOGUS99", "TEST01"]

# RATE_VALUES = [800, 1000, 1200, 1500, 2000, 2500, 3000]

# BASE_DATE = datetime(2026, 1, 1)


# # -----------------------------
# # HELPERS
# # -----------------------------

# def random_timestamp():
#     days = random.randint(0, 90)
#     hours = random.randint(0, 23)
#     mins = random.randint(0, 59)
#     return BASE_DATE + timedelta(days=days, hours=hours, minutes=mins)


# def dirty_timestamp(dt):
#     formats = [
#         "%Y/%m/%d %H:%M",
#         "%d-%m-%Y %H:%M",
#         "%Y-%m-%d %H:%M",
#         "%Y-%m-%dT%H:%M",
#         "%Y-%m-%d %H:%M:%S",
#     ]
#     return dt.strftime(random.choice(formats))


# def dirty_vehicle(vehicle):
#     variants = [
#         vehicle,
#         vehicle.lower(),
#         f" {vehicle} ",
#         vehicle.replace("-", " "),
#     ]
#     return random.choice(variants)


# def dirty_rate(rate):
#     templates = [
#         f"₹{rate}/day",
#         f"{rate}/day",
#         f"Rs.{rate}/day",
#         f"{rate}",
#     ]
#     return random.choice(templates)


# def dirty_fuel(value):
#     options = [
#         f"{int(value*100)}%",
#         f"{value:.2f}",
#         f"{int(value*100)} %",
#     ]
#     return random.choice(options)


# def dirty_odo(v):
#     options = [
#         f"{v} km",
#         f"{v:,}km",
#         f"{v:,} km",
#         str(v),
#     ]
#     return random.choice(options)


# def random_license():
#     if random.random() < 0.1:
#         return ""
#     return f"DL-{random.randint(100000,999999)}"


# def random_promo():
#     r = random.random()
#     if r < 0.4:
#         return ""
#     if r < 0.7:
#         return random.choice(PROMOS_VALID)
#     return random.choice(PROMOS_INVALID)


# def random_gps():
#     lat = round(random.uniform(12.8, 13.2), random.choice([2,4,6]))
#     lon = round(random.uniform(77.4, 77.7), random.choice([2,4,6]))
#     return lat, lon


# def random_speed():
#     if random.random() < 0.35:
#         return str(random.randint(120,180))
#     return str(random.randint(40,100))


# def random_notes():
#     notes = [
#         "minor scratch on bumper",
#         "dent found on door",
#         "Contact Rahul at 9876543210",
#         "Email: test@gmail.com",
#         "Normal rental",
#         "",
#     ]
#     return random.choice(notes)


# # -----------------------------
# # MAIN GENERATOR
# # -----------------------------

# def generate_rows(num_records=2000, seed=42):

#     random.seed(seed)

#     rows = []

#     for i in range(num_records):

#         res_id = f"RES-{str(i+1).zfill(5)}"

#         vehicle = dirty_vehicle(random.choice(VEHICLES))
#         city_clean = random.choice(CITIES)

#         pickup = random_timestamp()
#         duration = random.randint(4,240)

#         return_time = pickup + timedelta(hours=duration)

#         odo_start = random.randint(5000,120000)
#         distance = random.randint(10,2000)

#         if random.random() < 0.05:
#             odo_end = odo_start - random.randint(10,500)
#         else:
#             odo_end = odo_start + distance

#         fuel = round(random.uniform(0.0,1.0),2)

#         rate = random.choice(RATE_VALUES)

#         lat, lon = random_gps()

#         gst = round(rate * 0.05,2)
#         total = rate + gst

#         rows.append({

#             "Reservation_ID":res_id,
#             "Vehicle_ID":vehicle,
#             "Pickup_TS":dirty_timestamp(pickup),
#             "Return_TS":dirty_timestamp(return_time),

#             "Odo_Start":dirty_odo(odo_start),
#             "Odo_End":dirty_odo(odo_end),

#             "Fuel_Level":dirty_fuel(fuel),

#             "Rate":dirty_rate(rate),

#             "City":random.choice(CITY_VARIANTS[city_clean]),

#             "Payment":random.choice(["UPI","upi","Card","card","cash"]),

#             "Driver_License":random_license(),

#             "Promo_Code":random_promo(),

#             "GPS_Lat":lat,
#             "GPS_Lon":lon,

#             "Max_Speed_kmh":random_speed(),
#             "Harsh_Events":random.randint(0,6),

#             "Notes":random_notes(),
#             "Customer_Feedback":random_notes(),

#             "Rate_Plan":random.choice(["eco","standard","prem"]),

#             "GST_Amount":gst,
#             "Total_Amount":total
#         })


#     # duplicates
#     for _ in range(80):
#         rows.append(random.choice(rows).copy())

#     random.shuffle(rows)

#     return rows


# # -----------------------------
# # WRITE CSV
# # -----------------------------

# def write_csv(rows, output_path):

#     fieldnames = list(rows[0].keys())

#     with open(output_path,"w",newline="",encoding="utf-8") as f:

#         writer = csv.DictWriter(f,fieldnames=fieldnames)

#         writer.writeheader()
#         writer.writerows(rows)




import csv
import os
import random
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "../../data/raw")

os.makedirs(RAW_DIR, exist_ok=True)

RES_FILE = os.path.join(RAW_DIR, "reservations_raw.csv")
TEL_FILE = os.path.join(RAW_DIR, "telematics_raw.csv")
BILL_FILE = os.path.join(RAW_DIR, "billing_raw.csv")
FINAL_FILE = os.path.join(RAW_DIR, "car_rental_raw.csv")

random.seed(42)

VEHICLES = [f"CAR-{str(i).zfill(2)}" for i in range(1,31)]
CITIES = ["Bengaluru","Mumbai","Delhi","Hyderabad","Chennai","Kolkata"]
PAYMENTS = ["UPI","CARD","CASH","WALLET"]

BASE_DATE = datetime(2026,1,1)


def random_timestamp():
    return BASE_DATE + timedelta(
        days=random.randint(0,90),
        hours=random.randint(0,23),
        minutes=random.randint(0,59)
    )


def generate_reservations(n=2000):

    rows=[]

    for i in range(n):

        res_id=f"RES-{str(i+1).zfill(5)}"

        pickup=random_timestamp()
        return_ts=pickup+timedelta(hours=random.randint(4,200))

        rows.append({
            "Reservation_ID":res_id,
            "Vehicle_ID":random.choice(VEHICLES),
            "Pickup_TS":pickup.strftime("%Y-%m-%d %H:%M"),
            "Return_TS":return_ts.strftime("%Y-%m-%d %H:%M"),
            "City":random.choice(CITIES),
            "Payment":random.choice(PAYMENTS)
        })

    return rows


def generate_telematics(res_ids):

    rows=[]

    for r in res_ids:

        start=random.randint(5000,120000)
        end=start+random.randint(50,1500)

        rows.append({
            "Reservation_ID":r,
            "Odo_Start":start,
            "Odo_End":end,
            "Fuel_Level":round(random.uniform(0,1),2),
            "GPS_Lat":round(random.uniform(12,28),4),
            "GPS_Lon":round(random.uniform(72,88),4),
            "Max_Speed_kmh":random.randint(40,150),
            "Harsh_Events":random.randint(0,6)
        })

    return rows


def generate_billing(res_ids):

    rows=[]

    for r in res_ids:

        rate=random.choice([800,1000,1500,2000,2500,3000])

        gst=round(rate*0.05,2)

        rows.append({
            "Reservation_ID":r,
            "Rate":rate,
            "Promo_Code":"",
            "GST_Amount":gst,
            "Total_Amount":rate+gst,
            "Rate_Plan":"standard"
        })

    return rows


def write_csv(path,rows):

    with open(path,"w",newline="",encoding="utf-8") as f:

        writer=csv.DictWriter(f,fieldnames=list(rows[0].keys()))

        writer.writeheader()
        writer.writerows(rows)


def merge_datasets():

    import pandas as pd

    res=pd.read_csv(RES_FILE)
    tel=pd.read_csv(TEL_FILE)
    bill=pd.read_csv(BILL_FILE)

    merged=res.merge(tel,on="Reservation_ID").merge(bill,on="Reservation_ID")

    merged["Driver_License"]=""
    merged["Notes"]=""
    merged["Customer_Feedback"]=""

    merged.to_csv(FINAL_FILE,index=False)


def generate_all():

    reservations=generate_reservations()

    res_ids=[r["Reservation_ID"] for r in reservations]

    telematics=generate_telematics(res_ids)
    billing=generate_billing(res_ids)

    write_csv(RES_FILE,reservations)
    write_csv(TEL_FILE,telematics)
    write_csv(BILL_FILE,billing)

    merge_datasets()

    return len(reservations)


if __name__=="__main__":

    count=generate_all()

    print("Datasets generated:",count)