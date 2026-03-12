"""
Deduplication & Fraud Detection Module
Developer 4 - Responsible for removing duplicates and detecting suspicious activity.

Features:
- Remove duplicate reservations by Reservation_ID
- Detect overlapping bookings for the same vehicle
- Detect odometer rollback patterns
- Tag suspicious records with a fraud risk score
"""

from datetime import datetime
from collections import defaultdict


TS_FORMAT = "%Y-%m-%d %H:%M"


def remove_duplicates(records):
    """
    Remove duplicate reservations based on Reservation_ID.
    Keeps the first occurrence of each ID.

    Args:
        records: List of record dictionaries.

    Returns:
        tuple: (unique_records, num_duplicates_removed)
    """
    seen = set()
    unique = []
    duplicates_count = 0

    for record in records:
        res_id = record.get("Reservation_ID", "")
        if res_id in seen:
            duplicates_count += 1
        else:
            seen.add(res_id)
            unique.append(record)

    return unique, duplicates_count


def detect_overlapping_bookings(records):
    """
    Detect overlapping bookings for the same vehicle.
    Two bookings overlap if the time ranges [Pickup_TS, Return_TS] intersect.

    Args:
        records: List of record dictionaries.

    Returns:
        set: Reservation_IDs flagged for overlapping bookings.
    """
    # Group by Vehicle_ID
    vehicle_bookings = defaultdict(list)
    for record in records:
        vid = record.get("Vehicle_ID", "")
        pickup = record.get("Pickup_TS", "")
        return_ts = record.get("Return_TS", "")
        res_id = record.get("Reservation_ID", "")

        try:
            pickup_dt = datetime.strptime(str(pickup), TS_FORMAT)
            return_dt = datetime.strptime(str(return_ts), TS_FORMAT)
            vehicle_bookings[vid].append((pickup_dt, return_dt, res_id))
        except (ValueError, TypeError):
            continue

    flagged = set()
    for vid, bookings in vehicle_bookings.items():
        # Sort by pickup time
        bookings.sort(key=lambda x: x[0])
        for i in range(len(bookings)):
            for j in range(i + 1, len(bookings)):
                # Check overlap: A overlaps B if A.start < B.end and B.start < A.end
                a_start, a_end, a_id = bookings[i]
                b_start, b_end, b_id = bookings[j]
                if a_start < b_end and b_start < a_end:
                    flagged.add(a_id)
                    flagged.add(b_id)
                else:
                    # Since sorted, no further overlap possible for this i
                    break

    return flagged


def detect_odometer_rollback(records):
    """
    Detect sequential odometer rollback for the same vehicle.
    If a vehicle's Odo_Start in a later booking is less than Odo_End in an earlier booking,
    flag both reservations.

    Args:
        records: List of record dictionaries.

    Returns:
        set: Reservation_IDs flagged for odometer rollback.
    """
    vehicle_readings = defaultdict(list)
    for record in records:
        vid = record.get("Vehicle_ID", "")
        pickup = record.get("Pickup_TS", "")
        res_id = record.get("Reservation_ID", "")

        try:
            pickup_dt = datetime.strptime(str(pickup), TS_FORMAT)
            odo_start = int(record.get("Odo_Start", 0))
            odo_end = int(record.get("Odo_End", 0))
            vehicle_readings[vid].append((pickup_dt, odo_start, odo_end, res_id))
        except (ValueError, TypeError):
            continue

    flagged = set()
    for vid, readings in vehicle_readings.items():
        readings.sort(key=lambda x: x[0])
        for i in range(1, len(readings)):
            prev_end = readings[i - 1][2]
            curr_start = readings[i][1]
            if curr_start < prev_end:
                flagged.add(readings[i - 1][3])
                flagged.add(readings[i][3])

    return flagged


def compute_fraud_risk(records):
    """
    Compute a fraud risk score for each record and tag suspicious ones.

    Risk factors:
    - Short rental (< 4 hours) with large distance (> 500 km): +3
    - Overlapping booking: +2
    - Odometer rollback: +3

    Fraud risk levels:
    - 0: No risk
    - 1-2: Low risk
    - 3-4: Medium risk
    - 5+: High risk

    Args:
        records: List of record dictionaries.

    Returns:
        list[dict]: Records with 'Fraud_Risk_Score' and 'Fraud_Risk_Level' fields.
    """
    overlap_flagged = detect_overlapping_bookings(records)
    rollback_flagged = detect_odometer_rollback(records)

    enriched = []
    for record in records:
        rec = record.copy()
        score = 0
        res_id = rec.get("Reservation_ID", "")

        # Check short rental with large distance
        try:
            pickup_dt = datetime.strptime(str(rec.get("Pickup_TS", "")), TS_FORMAT)
            return_dt = datetime.strptime(str(rec.get("Return_TS", "")), TS_FORMAT)
            hours = (return_dt - pickup_dt).total_seconds() / 3600
            distance = int(rec.get("Odo_End", 0)) - int(rec.get("Odo_Start", 0))
            if hours < 4 and distance > 500:
                score += 3
        except (ValueError, TypeError):
            pass

        # Overlapping booking
        if res_id in overlap_flagged:
            score += 2

        # Odometer rollback
        if res_id in rollback_flagged:
            score += 3

        rec["Fraud_Risk_Score"] = score
        if score == 0:
            rec["Fraud_Risk_Level"] = "None"
        elif score <= 2:
            rec["Fraud_Risk_Level"] = "Low"
        elif score <= 4:
            rec["Fraud_Risk_Level"] = "Medium"
        else:
            rec["Fraud_Risk_Level"] = "High"

        enriched.append(rec)

    return enriched


def deduplicate_and_flag(records):
    """
    Full deduplication and fraud detection pipeline.

    Args:
        records: List of validated record dictionaries.

    Returns:
        tuple: (processed_records, num_duplicates)
    """
    unique_records, num_duplicates = remove_duplicates(records)
    enriched_records = compute_fraud_risk(unique_records)
    return enriched_records, num_duplicates
