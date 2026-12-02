
"""
process_lifestyle.py
Translates raw UK vehicle metrics into real-world consumer utility indicators.
"""

import json
import os
from typing import Dict, Any

INPUT_FILE = "uk_cars_raw.json"
OUTPUT_FILE = "uk_cars_processed.json"

def evaluate_stroller_test(extra_spec: Dict[str, Any]) -> Dict[str, Any]:
    """
    The Stroller Test: Maps raw cubic boot capacities (liters) into intuitive parental metrics.
    """
    boot_capacity = extra_spec.get("cargo_volume", extra_spec.get("trunk_volume", None))
    
    if boot_capacity is None:
        return {
            "grade": "Data Unavailable",
            "description": "Boot space dimensions not supplied by API for this trim. Verification required.",
            "value_liters": None
        }
        
    try:
        liters = float(boot_capacity)
    except (ValueError, TypeError):
        return {
            "grade": "Format Mismatch",
            "description": f"Unable to safely calculate boot volume from data string: '{boot_capacity}'",
            "value_liters": None
        }

    if liters < 250:
        return {
            "grade": "Tight Squeeze",
            "description": "Will not fit a standard pram. Requires folding down rear passenger seats completely.",
            "value_liters": liters
        }
    elif 250 <= liters < 450:
        return {
            "grade": "Standard Pram Compatible",
            "description": "Fits standard umbrella strollers and compact frame prams with minimal strategic packing.",
            "value_liters": liters
        }
    elif 450 <= liters < 600:
        return {
            "grade": "Full Family Pack",
            "description": "Easily accommodates full-size premium prams, travel chassis systems, and weekly groceries together.",
            "value_liters": liters
        }
    else:
        return {
            "grade": "Expansive Utility Tier",
            "description": "Massive luggage layout. Accommodates multi-child double prams or lifestyle luggage seamlessly.",
            "value_liters": liters
        }

def evaluate_ulez_compliance(build_spec: Dict[str, Any]) -> Dict[str, Any]:
    """
    UK Environmental Map: Formulates London/UK ULEZ liability metrics based on fuel matrix parameters.
    """
    fuel_type = str(build_spec.get("fuel_type", "")).strip().lower()
    co2_val = build_spec.get("co2", None)
    
    if fuel_type in ["electric", "ev", "bev"]:
        return {"status": "ULEZ Exempt", "daily_fee_gbp": 0.00, "rationale": "Pure Electric Powertrain."}
    
    if fuel_type in ["hybrid", "phev", "mhev"]:
        return {"status": "ULEZ Exempt", "daily_fee_gbp": 0.00, "rationale": "Hybrid battery architecture meets low-emission benchmark limits."}

    try:
        co2 = float(co2_val) if co2_val is not None else None
    except (ValueError, TypeError):
        co2 = None

    if "diesel" in fuel_type:
        if co2 and co2 <= 120:
            return {"status": "ULEZ Exempt", "daily_fee_gbp": 0.00, "rationale": "Emissions signature matches modern Euro 6 baseline rules."}
        else:
            return {"status": "Subject to Daily Fee", "daily_fee_gbp": 12.50, "rationale": "Legacy diesel array likely violates particulate matter tolerances."}
            
    if co2 and co2 > 175:
        return {"status": "Subject to Daily Fee", "daily_fee_gbp": 12.50, "rationale": "High-emissions petrol configuration exceeding statutory urban limits."}
        
    return {"status": "ULEZ Exempt", "daily_fee_gbp": 0.00, "rationale": "Standard petrol engine meets compliance emission tolerances."}

def evaluate_insurance_running_costs(build_spec: Dict[str, Any]) -> Dict[str, Any]:
    """
    Running Cost Matrix: Maps UK Insurance groups 1-50 to readable running cost thresholds.
    """
    ins_group_raw = build_spec.get("insurance_group", None)
    
    if not ins_group_raw:
        return {"tier": "Moderate / Unclassified", "profile": "Standard market rates apply. Direct quote advised."}
        
    try:
        group = int(ins_group_raw)
    except (ValueError, TypeError):
        return {"tier": "Unknown Format", "profile": f"Could not map group field: '{ins_group_raw}'"}

    if 1 <= group <= 12:
        return {"tier": "Very Cheap Insurance", "profile": f"UK Group {group}. Lowest insurance premiums; optimal for newer drivers."}
    elif 13 <= group <= 25:
        return {"tier": "Moderate Insurance", "profile": f"UK Group {group}. Balanced fleet average running premiums."}
    elif 26 <= group <= 40:
        return {"tier": "Premium Insurance Tier", "profile": f"UK Group {group}. High spec value metrics mean elevated risk premium structures."}
    elif 41 <= group <= 50:
        return {"tier": "Hyper-Performance Rates", "profile": f"UK Group {group}. Special underwriting or tracking equipment frequently mandated."}
    else:
        return {"tier": "Out of Index Bounds", "profile": f"Value '{group}' sits outside standard 1-50 range."}

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"[!] Processing failed. Dependency file '{INPUT_FILE}' not found. Run harvest_cars.py first.")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        raw_payload = json.load(f)

    raw_listings = raw_payload.get("listings", [])
    processed_listings = []

    print(f"[*] Processing {len(raw_listings)} listings into consumer lifestyle objects...")

    for listing in raw_listings:
        build_spec = listing.get("build", {})
        extra_spec = listing.get("extra", {})

        stroller_data = evaluate_stroller_test(extra_spec)
        ulez_data = evaluate_ulez_compliance(build_spec)
        insurance_data = evaluate_insurance_running_costs(build_spec)

        transformed_car = {
            "id": listing.get("id"),
            "vin": listing.get("vin"),
            "heading": listing.get("heading") or f"{build_spec.get('make', '')} {build_spec.get('model', '')} {build_spec.get('trim', '')}".strip(),
            "price_gbp": listing.get("price"),
            "miles": listing.get("miles"),
            "year": build_spec.get("year"),
            "make": str(build_spec.get("make", "")).lower(),
            "model": build_spec.get("model"),
            "trim": build_spec.get("trim"),
            "bhp": build_spec.get("hp") or extra_spec.get("horsepower"),
            "torque": extra_spec.get("torque"),
            "top_speed": extra_spec.get("top_speed"),
            "zero60": extra_spec.get("zero_60") or extra_spec.get("acceleration_0_60"),
            "media_urls": listing.get("media", {}).get("photo_links", []),
            "lifestyle_indicators": {
                "stroller_test": stroller_data,
                "ulez_environmental": ulez_data,
                "insurance_running_cost": insurance_data
            }
        }
        processed_listings.append(transformed_car)

    enterprise_output = {
        "market_region": "United Kingdom",
        "currency": "GBP",
        "processed_count": len(processed_listings),
        "listings": processed_listings
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out_f:
        json.dump(enterprise_output, out_f, indent=2, ensure_ascii=False)

    print(f"[✓] Processing successful! Enriched file exported to: ./{OUTPUT_FILE}")

if __name__ == "__main__":
    main()