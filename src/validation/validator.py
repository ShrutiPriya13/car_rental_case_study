"""
Data Validation Module
Developer 3 - Responsible for validating cleaned car rental records.

Validation rules:
- Return_TS must be after Pickup_TS
- Odo_End must be >= Odo_Start
- Fuel fraction must be between 0 and 1
- Payment method must be one of: UPI, CARD, CASH, WALLET
- Critical fields must not be None/empty
"""

from datetime import datetime


VALID_PAYMENTS = {"UPI", "CARD", "CASH", "WALLET"}
TS_FORMAT = "%Y-%m-%d %H:%M"


def validate_timestamps(record):
    """
    Check that Return_TS is after Pickup_TS.
    Returns (is_valid, reason).
    """
    pickup = record.get("Pickup_TS")
    return_ts = record.get("Return_TS")

    if not pickup or not return_ts:
        return False, "Missing timestamp(s)"

    try:
        pickup_dt = datetime.strptime(str(pickup), TS_FORMAT)
        return_dt = datetime.strptime(str(return_ts), TS_FORMAT)
    except (ValueError, TypeError):
        return False, "Unparseable timestamp(s)"

    if return_dt <= pickup_dt:
        return False, f"Return_TS ({return_ts}) not after Pickup_TS ({pickup})"

    return True, ""


def validate_odometer(record):
    """
    Check that Odo_End >= Odo_Start.
    Returns (is_valid, reason).
    """
    odo_start = record.get("Odo_Start")
    odo_end = record.get("Odo_End")

    if odo_start is None or odo_end is None:
        return False, "Missing odometer value(s)"

    try:
        start = int(odo_start)
        end = int(odo_end)
    except (ValueError, TypeError):
        return False, "Non-numeric odometer value(s)"

    if end < start:
        return False, f"Odo_End ({end}) < Odo_Start ({start})"

    return True, ""


def validate_fuel_level(record):
    """
    Check that Fuel_Level is between 0 and 1 (inclusive).
    Returns (is_valid, reason).
    """
    fuel = record.get("Fuel_Level")

    if fuel is None:
        return False, "Missing fuel level"

    try:
        fuel_val = float(fuel)
    except (ValueError, TypeError):
        return False, "Non-numeric fuel level"

    if fuel_val < 0 or fuel_val > 1:
        return False, f"Fuel_Level ({fuel_val}) out of range [0, 1]"

    return True, ""


def validate_payment(record):
    """
    Check that Payment is a valid method.
    Returns (is_valid, reason).
    """
    payment = record.get("Payment")

    if not payment:
        return False, "Missing payment method"

    if str(payment).strip().upper() not in VALID_PAYMENTS:
        return False, f"Invalid payment method: {payment}"

    return True, ""


def validate_required_fields(record):
    """
    Check that critical fields are not None or empty.
    Returns (is_valid, reason).
    """
    required = ["Reservation_ID", "Vehicle_ID", "Pickup_TS", "Return_TS",
                 "Odo_Start", "Odo_End", "Rate", "City"]

    for field in required:
        val = record.get(field)
        if val is None or (isinstance(val, str) and val.strip() == ""):
            return False, f"Missing required field: {field}"

    return True, ""


def validate_record(record):
    """
    Run all validations on a single record.

    Args:
        record: Cleaned record dictionary.

    Returns:
        tuple: (is_valid: bool, reasons: list[str])
    """
    validators = [
        validate_required_fields,
        validate_timestamps,
        validate_odometer,
        validate_fuel_level,
        validate_payment,
    ]

    reasons = []
    for validator_fn in validators:
        is_valid, reason = validator_fn(record)
        if not is_valid:
            reasons.append(reason)

    return len(reasons) == 0, reasons


def validate_all(records):
    """
    Validate all records and split into valid and rejected.

    Args:
        records: List of cleaned record dictionaries.

    Returns:
        tuple: (valid_records, rejected_records)
            rejected_records include a 'Rejection_Reasons' field.
    """
    valid = []
    rejected = []

    for record in records:
        is_valid, reasons = validate_record(record)
        if is_valid:
            valid.append(record)
        else:
            rejected_record = record.copy()
            rejected_record["Rejection_Reasons"] = "; ".join(reasons)
            rejected.append(rejected_record)

    return valid, rejected
