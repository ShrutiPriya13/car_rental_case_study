"""
Analytics & KPI Transformation Module
Developer 5 - Responsible for computing business metrics and KPIs.

Computes:
- Distance driven (km)
- Rental duration (hours)
- Revenue per reservation
- Cost per km
- Fleet utilization (total rental hours per vehicle)
- Revenue by city
- Average rental duration
- Vehicle usage frequency
"""

from datetime import datetime
from collections import defaultdict


TS_FORMAT = "%Y-%m-%d %H:%M"


def compute_record_metrics(record):
    """
    Compute per-record metrics: distance, duration, revenue, cost per km.

    Args:
        record: A single record dictionary.

    Returns:
        dict: Record enriched with computed metrics.
    """
    rec = record.copy()

    # Distance driven
    try:
        odo_start = int(rec.get("Odo_Start", 0))
        odo_end = int(rec.get("Odo_End", 0))
        rec["Distance_km"] = odo_end - odo_start
    except (ValueError, TypeError):
        rec["Distance_km"] = 0

    # Rental duration in hours
    try:
        pickup_dt = datetime.strptime(str(rec.get("Pickup_TS", "")), TS_FORMAT)
        return_dt = datetime.strptime(str(rec.get("Return_TS", "")), TS_FORMAT)
        delta = return_dt - pickup_dt
        rec["Rental_Hours"] = round(delta.total_seconds() / 3600, 2)
    except (ValueError, TypeError):
        rec["Rental_Hours"] = 0

    # Revenue (daily rate)
    try:
        rec["Revenue"] = int(rec.get("Rate", 0))
    except (ValueError, TypeError):
        rec["Revenue"] = 0

    # Cost per km
    if rec["Distance_km"] and rec["Distance_km"] > 0:
        rec["Cost_per_km"] = round(rec["Revenue"] / rec["Distance_km"], 2)
    else:
        rec["Cost_per_km"] = 0

    return rec


def compute_fleet_utilization(records):
    """
    Compute total rental hours per vehicle.

    Args:
        records: List of enriched record dictionaries.

    Returns:
        dict: {Vehicle_ID: total_rental_hours}
    """
    utilization = defaultdict(float)
    for rec in records:
        vid = rec.get("Vehicle_ID", "")
        hours = rec.get("Rental_Hours", 0)
        utilization[vid] += hours
    return dict(utilization)


def compute_revenue_by_city(records):
    """
    Compute total revenue by city.

    Args:
        records: List of enriched record dictionaries.

    Returns:
        dict: {City: total_revenue}
    """
    revenue = defaultdict(int)
    for rec in records:
        city = rec.get("City", "Unknown")
        rev = rec.get("Revenue", 0)
        revenue[city] += rev
    return dict(revenue)


def compute_avg_rental_duration(records):
    """
    Compute average rental duration across all records.

    Args:
        records: List of enriched record dictionaries.

    Returns:
        float: Average rental hours.
    """
    if not records:
        return 0.0
    total = sum(r.get("Rental_Hours", 0) for r in records)
    return round(total / len(records), 2)


def compute_vehicle_usage_frequency(records):
    """
    Count number of rentals per vehicle.

    Args:
        records: List of record dictionaries.

    Returns:
        dict: {Vehicle_ID: count}
    """
    freq = defaultdict(int)
    for rec in records:
        vid = rec.get("Vehicle_ID", "")
        freq[vid] += 1
    return dict(freq)


def transform_all(records):
    """
    Apply all transformations and compute all KPIs.

    Args:
        records: List of deduplicated, validated record dictionaries.

    Returns:
        tuple: (enriched_records, summary_stats)
            summary_stats is a dict with aggregate KPIs.
    """
    # Compute per-record metrics
    enriched = [compute_record_metrics(r) for r in records]

    # Aggregate KPIs
    fleet_util = compute_fleet_utilization(enriched)
    revenue_by_city = compute_revenue_by_city(enriched)
    avg_duration = compute_avg_rental_duration(enriched)
    usage_freq = compute_vehicle_usage_frequency(enriched)

    # Top vehicles by utilization
    top_vehicles = sorted(fleet_util.items(), key=lambda x: x[1], reverse=True)[:10]

    # Top cities by revenue
    top_cities = sorted(revenue_by_city.items(), key=lambda x: x[1], reverse=True)

    # Fraud risk distribution
    fraud_dist = defaultdict(int)
    for rec in enriched:
        level = rec.get("Fraud_Risk_Level", "None")
        fraud_dist[level] += 1

    summary = {
        "total_records": len(enriched),
        "total_distance_km": sum(r.get("Distance_km", 0) for r in enriched),
        "total_revenue": sum(r.get("Revenue", 0) for r in enriched),
        "avg_rental_hours": avg_duration,
        "avg_distance_km": round(
            sum(r.get("Distance_km", 0) for r in enriched) / max(len(enriched), 1), 2
        ),
        "avg_cost_per_km": round(
            sum(r.get("Cost_per_km", 0) for r in enriched) / max(len(enriched), 1), 2
        ),
        "top_vehicles_by_utilization": top_vehicles,
        "revenue_by_city": dict(top_cities),
        "vehicle_usage_frequency": dict(
            sorted(usage_freq.items(), key=lambda x: x[1], reverse=True)[:10]
        ),
        "fraud_risk_distribution": dict(fraud_dist),
    }

    return enriched, summary
