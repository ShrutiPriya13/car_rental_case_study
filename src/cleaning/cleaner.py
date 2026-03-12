"""
Data Cleaning Module
Developer 2 - Responsible for cleaning and normalizing raw car rental data.

Handles:
- Vehicle ID normalization (trim, uppercase)
- Timestamp normalization (unified format, invalid minute correction)
- Odometer cleaning (remove commas, units, convert to int)
- Fuel level normalization (percent to fraction)
- Rate normalization (remove currency symbols and /day)
- City normalization (abbreviation mapping)
- Payment method normalization (uppercase standardization)
"""

import re
from datetime import datetime, timedelta


# City normalization mapping
CITY_MAP = {
    "blr": "Bengaluru",
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "mumbai": "Mumbai",
    "delhi": "Delhi",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
    "chennai": "Chennai",
    "kolkata": "Kolkata",
}

# Payment normalization
VALID_PAYMENTS = {"UPI", "CARD", "CASH", "WALLET"}

# Timestamp parsing formats to try
TIMESTAMP_PARSE_FORMATS = [
    "%Y/%m/%d %H:%M",
    "%Y-%m-%d %H:%M",
    "%d-%m-%Y %H:%M",
    "%Y-%m-%d %H:%M:%S",
    "%d/%m/%Y %H:%M",
]

TARGET_TS_FORMAT = "%Y-%m-%d %H:%M"


def clean_vehicle_id(value):
    """Trim whitespace and convert to uppercase."""
    if not value:
        return value
    return value.strip().upper()


def _fix_invalid_minutes(ts_str):
    """
    Fix invalid minute values in timestamps.
    E.g., 10:75 → carry over: hour+1, minutes = 75-60 = 15 → 11:15
    Returns the corrected string.
    """
    # Find the time portion (HH:MM or HH:MM:SS)
    match = re.search(r'(\d{1,2}):(\d{2})(?::(\d{2}))?', ts_str)
    if not match:
        return ts_str

    hour = int(match.group(1))
    minute = int(match.group(2))
    second = int(match.group(3)) if match.group(3) else None

    if minute >= 60:
        extra_hours = minute // 60
        minute = minute % 60
        hour = (hour + extra_hours) % 24

    if second is not None:
        new_time = f"{hour:02d}:{minute:02d}:{second:02d}"
    else:
        new_time = f"{hour:02d}:{minute:02d}"

    return ts_str[:match.start()] + new_time + ts_str[match.end():]


def clean_timestamp(value):
    """
    Normalize timestamp to YYYY-MM-DD HH:MM format.
    Fixes invalid minutes before parsing.
    Returns normalized string or None if unparseable.
    """
    if not value or not value.strip():
        return None

    value = value.strip()
    value = _fix_invalid_minutes(value)

    for fmt in TIMESTAMP_PARSE_FORMATS:
        try:
            dt = datetime.strptime(value, fmt)
            return dt.strftime(TARGET_TS_FORMAT)
        except ValueError:
            continue

    return None


def clean_odometer(value):
    """
    Clean odometer string: remove commas, units, convert to int.
    '45,000 km' → 45000
    Returns int or None.
    """
    if not value:
        return None

    value = str(value).strip()
    # Remove units
    value = re.sub(r'[kK][mM]', '', value)
    # Remove commas
    value = value.replace(',', '')
    # Remove remaining non-numeric characters except minus
    value = value.strip()

    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None


def clean_fuel_level(value):
    """
    Normalize fuel level to a float between 0 and 1.
    '50%' → 0.50, '0.5' → 0.50
    Returns float or None.
    """
    if not value:
        return None

    value = str(value).strip()

    # Check if percentage format
    if '%' in value:
        value = value.replace('%', '').strip()
        try:
            return round(float(value) / 100, 2)
        except (ValueError, TypeError):
            return None
    else:
        try:
            return round(float(value), 2)
        except (ValueError, TypeError):
            return None


def clean_rate(value):
    """
    Normalize rate: remove ₹, commas, /day, convert to int.
    '₹1,500/day' → 1500
    Returns int or None.
    """
    if not value:
        return None

    value = str(value).strip()
    # Remove currency symbol
    value = value.replace('₹', '')
    # Remove /day
    value = re.sub(r'/day', '', value, flags=re.IGNORECASE)
    # Remove commas
    value = value.replace(',', '')
    value = value.strip()

    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None


def clean_city(value):
    """
    Normalize city name using mapping.
    'blr' → 'Bengaluru', 'bangalore' → 'Bengaluru'
    """
    if not value:
        return value
    key = value.strip().lower()
    return CITY_MAP.get(key, value.strip().title())


def clean_payment(value):
    """
    Normalize payment method to uppercase.
    'upi' → 'UPI', 'card' → 'CARD'
    """
    if not value:
        return value
    normalized = value.strip().upper()
    if normalized in VALID_PAYMENTS:
        return normalized
    return normalized


def clean_record(record):
    """
    Apply all cleaning transformations to a single record.

    Args:
        record: Dictionary representing one row of data.

    Returns:
        dict: Cleaned record.
    """
    cleaned = record.copy()

    cleaned["Vehicle_ID"] = clean_vehicle_id(cleaned.get("Vehicle_ID", ""))
    cleaned["Pickup_TS"] = clean_timestamp(cleaned.get("Pickup_TS", ""))
    cleaned["Return_TS"] = clean_timestamp(cleaned.get("Return_TS", ""))
    cleaned["Odo_Start"] = clean_odometer(cleaned.get("Odo_Start", ""))
    cleaned["Odo_End"] = clean_odometer(cleaned.get("Odo_End", ""))
    cleaned["Fuel_Level"] = clean_fuel_level(cleaned.get("Fuel_Level", ""))
    cleaned["Rate"] = clean_rate(cleaned.get("Rate", ""))
    cleaned["City"] = clean_city(cleaned.get("City", ""))
    cleaned["Payment"] = clean_payment(cleaned.get("Payment", ""))

    return cleaned


def clean_all(records):
    """
    Clean all records in the dataset.

    Args:
        records: List of raw record dictionaries.

    Returns:
        list[dict]: List of cleaned record dictionaries.
    """
    return [clean_record(r) for r in records]
