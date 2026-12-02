#!/usr/bin/env python3
"""
query_lifestyle.py
A command-line exploration utility to search our processed UK car database
using lifestyle parameters instead of boring technical specifications.
"""

import json
import os
from typing import List, Dict, Any

PROCESSED_FILE = "uk_cars_processed.json"

def load_processed_database() -> List[Dict[str, Any]]:
    if not os.path.exists(PROCESSED_FILE):
        print(f"[!] Error: Clean database '{PROCESSED_FILE}' not found. Please execute process_lifestyle.py first.")
        return []
        
    with open(PROCESSED_FILE, "r", encoding="utf-8") as f:
        payload = json.load(f)
    return payload.get("listings", [])

def filter_by_lifestyle(
    listings: List[Dict[str, Any]], 
    max_price: float = None,
    require_ulez_exempt: bool = False,
    min_stroller_grade: str = None,
    max_pence_per_mile: float = None
) -> List[Dict[str, Any]]:
    """
    Filters processed cars based strictly on real-world utility indicators.
    Handles unpriced or missing metrics safely without crashing.
    """
    matches = []
    
    # Hierarchy map to allow "minimum grade" filtering for prams
    stroller_hierarchy = {
        "Tight Squeeze": 1,
        "Standard Pram Compatible": 2,
        "Full Family Pack": 3,
        "Expansive Utility Tier": 4
    }

    for car in listings:
        metrics = car.get("lifestyle_indicators", {})
        
        # 1. Price check (Safely handle missing or None values)
        raw_price = car.get("price_gbp")
        price = float(raw_price) if raw_price is not None else 0.0
        
        if max_price and price > max_price:
            continue
            
        # 2. ULEZ check
        if require_ulez_exempt:
            if metrics.get("ulez_environmental", {}).get("status") != "ULEZ Exempt":
                continue
                
        # 3. Stroller capacity check
        if min_stroller_grade:
            current_grade = metrics.get("stroller_test", {}).get("grade")
            current_rank = stroller_hierarchy.get(current_grade, 0)
            target_rank = stroller_hierarchy.get(min_stroller_grade, 0)
            if current_rank < target_rank:
                continue
                
        # 4. Pence per mile efficiency check
        if max_pence_per_mile:
            ppm = metrics.get("uk_running_costs_tco", {}).get("pence_per_mile", 999.0)
            if ppm > max_pence_per_mile:
                continue
                
        matches.append(car)
        
    return matches

def display_results(results: List[Dict[str, Any]]):
    """Prints matching vehicles clearly formatted for evaluation."""
    if not results:
        print("\n[✕] No vehicles in the local database matched your lifestyle filters.")
        return

    print(f"\n[✓] Found {len(results)} matching lifestyle configurations:\n" + "="*70)
    for index, car in enumerate(results, 1):
        indicators = car["lifestyle_indicators"]
        
        # Format display price smoothly
        price_display = f"£{int(car['price_gbp']):,}" if car.get("price_gbp") else "Priced on Request"
        miles_display = f"{int(car['miles']):,}" if car.get("miles") else "N/A"
        
        print(f"{index}. {car.get('year', 'N/A')} {str(car.get('make', '')).upper()} {car.get('model', 'Model')} ({car.get('trim', 'Trim')})")
        print(f"   Price: {price_display} | Mileage: {miles_display} miles")
        print(f"   Stroller Space:  [{indicators['stroller_test']['grade']}]")
        print(f"   Urban Compliance:[{indicators['ulez_environmental']['status']}]")
        print(f"   Running Costs:   {indicators['uk_running_costs_tco']['pence_per_mile']}p per mile")
        print("-" * 70)

def main():
    print("[*] Loading processed UK vehicle registry...")
    database = load_processed_database()
    if not database:
        return
        
    print(f"[+] Active catalog contains {len(database)} indexed cars.")
    
    print("\n[*] Executing Lifestyle Search Query Profile...")
    print("    Filters: Max £45k, Must be ULEZ Exempt, Min Stroller: 'Standard Pram Compatible'")
    
    filtered_cars = filter_by_lifestyle(
        database,
        max_price=45000,
        require_ulez_exempt=True,
        min_stroller_grade="Standard Pram Compatible"
    )
    
    display_results(filtered_cars)

if __name__ == "__main__":
    main()