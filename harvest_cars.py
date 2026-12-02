
"""
harvest_cars.py - Ultimate Universal Multi-Brand Performance & Base Spec Pipeline
Target Market: United Kingdom / Global Developer Portal Compatibility
"""

import os
import json
import time
import requests
from typing import Dict, Any, List

API_KEY = os.getenv("MARKETCHECK_API_KEY", "mc_live_j1JmvLGIm9Xm533ODSGP08qjtSADfM6f")
BASE_URL = "https://api.marketcheck.com/v2/search/car/uk/active"
OUTPUT_FILE = "uk_cars_raw.json"

EXPANDED_FLEET = {
    "alfa romeo": [
        {"model": "Giulia", "trims": ["Sprint", "Quadrifoglio"]},
        {"model": "Stelvio", "trims": ["Veloce", "Quadrifoglio"]},
        {"model": "Tonale", "trims": ["Ti", "Veloce"]},
        {"model": "Junior", "trims": ["Elettrica", "Veloce"]}
    ],
    "audi": [
        {"model": "A1", "trims": ["Technik", "S Line"]},
        {"model": "A3", "trims": ["Sport", "S3", "RS3"]},
        {"model": "A5", "trims": ["S Line", "S5", "RS5"]},
        {"model": "A6", "trims": ["Sport", "S6", "RS6"]},
        {"model": "A7", "trims": ["S Line", "S7", "RS7"]},
        {"model": "A8", "trims": ["Sport", "S8"]},
        {"model": "Q2", "trims": ["Technik", "SQ2"]},
        {"model": "Q3", "trims": ["Sport", "RS Q3"]},
        {"model": "Q4 e-tron", "trims": ["Sport", "S Line"]},
        {"model": "Q5", "trims": ["Sport", "SQ5"]},
        {"model": "Q6 e-tron", "trims": ["Sport", "SQ6"]},
        {"model": "Q7", "trims": ["S Line", "SQ7"]},
        {"model": "Q8", "trims": ["S Line", "SQ8", "RS Q8"]},
        {"model": "e-tron GT", "trims": ["S", "RS"]}
    ],
    "bmw": [
        {"model": "1 Series", "trims": ["SE", "M Sport", "M135i"]},
        {"model": "2 Series", "trims": ["Sport", "M240i", "M2"]},
        {"model": "3 Series", "trims": ["SE", "M Sport", "M340i", "M3"]},
        {"model": "4 Series", "trims": ["M Sport", "M440i", "M4"]},
        {"model": "5 Series", "trims": ["M Sport", "M550i", "M5"]},
        {"model": "7 Series", "trims": ["Excellence", "M Sport"]},
        {"model": "8 Series", "trims": ["M Sport", "M850i", "M8"]},
        {"model": "X1", "trims": ["xLine", "M35i", "iX1"]},
        {"model": "X2", "trims": ["M Sport", "M35i", "iX2"]},
        {"model": "X3", "trims": ["xLine", "M40i", "X3 M", "iX3"]},
        {"model": "X5", "trims": ["xLine", "M50i", "X5 M"]},
        {"model": "X6", "trims": ["M Sport", "M50i", "X6 M"]},
        {"model": "X7", "trims": ["Excellence", "M60i"]},
        {"model": "i4", "trims": ["eDrive40", "M50"]},
        {"model": "i5", "trims": ["eDrive40", "M60"]},
        {"model": "i7", "trims": ["eDrive50", "M70"]},
        {"model": "iX", "trims": ["xDrive40", "M60"]},
        {"model": "XM", "trims": ["Base", "Label Red"]}
    ],
    "cupra": [
        {"model": "Leon", "trims": ["V1", "VZ3", "Estate R"]},
        {"model": "Formentor", "trims": ["V1", "VZ2", "VZ5"]},
        {"model": "Ateca", "trims": ["V1", "VZ"]},
        {"model": "Born", "trims": ["V1", "V3", "VZ"]},
        {"model": "Tavascan", "trims": ["V1", "VZ"]},
        {"model": "Terramar", "trims": ["V1", "VZ"]}
    ],
    "citroen": [
        {"model": "C3", "trims": ["Plus", "Max", "e-C3"]},
        {"model": "C4", "trims": ["Sense", "Max", "e-C4"]},
        {"model": "C5 Aircross", "trims": ["Plus", "Max"]},
        {"model": "Berlingo", "trims": ["Plus", "e-Berlingo"]}
    ],
    "ford": [
        {"model": "Puma", "trims": ["Titanium", "ST-Line", "ST"]},
        {"model": "Focus", "trims": ["Titanium", "ST-Line", "ST"]},
        {"model": "Kuga", "trims": ["Titanium", "ST-Line"]},
        {"model": "Mustang", "trims": ["GT", "Dark Horse"]},
        {"model": "Mustang Mach-E", "trims": ["Select", "Premium", "GT"]},
        {"model": "Ranger", "trims": ["XLT", "Wildtrak", "Raptor"]},
        {"model": "Explorer", "trims": ["Select", "Premium"]},
        {"model": "Capri", "trims": ["Select", "Premium"]}
    ],
    "fiat": [
        {"model": "500", "trims": ["La Prima", "Abarth 500e"]},
        {"model": "600", "trims": ["La Prima", "Abarth 600e"]}
    ],
    "honda": [
        {"model": "Civic", "trims": ["Sport", "Advance", "Type R"]},
        {"model": "Jazz", "trims": ["Elegance", "Advance"]},
        {"model": "HR-V", "trims": ["Elegance", "Advance"]},
        {"model": "CR-V", "trims": ["Elegance", "Advance"]}
    ],
    "hyundai": [
        {"model": "i10", "trims": ["Advance", "N Line"]},
        {"model": "i20", "trims": ["Advance", "N Line", "N"]},
        {"model": "i30", "trims": ["Premium", "N Line", "N"]},
        {"model": "Kona", "trims": ["Advance", "N Line", "Electric"]},
        {"model": "Tucson", "trims": ["Advance", "N Line", "Ultimate"]},
        {"model": "Santa Fe", "trims": ["Premium", "Ultimate"]},
        {"model": "Ioniq 5", "trims": ["Premium", "Ultimate", "N"]},
        {"model": "Ioniq 6", "trims": ["Premium", "Ultimate"]}
    ],
    "kia": [
        {"model": "Picanto", "trims": ["2", "GT-Line"]},
        {"model": "Niro", "trims": ["2", "GT-Line", "EV"]},
        {"model": "Sportage", "trims": ["2", "GT-Line", "Launch Edition"]},
        {"model": "Sorento", "trims": ["2", "Edition"]},
        {"model": "EV3", "trims": ["Air", "GT-Line"]},
        {"model": "EV6", "trims": ["Air", "GT-Line", "GT"]},
        {"model": "EV9", "trims": ["Air", "GT-Line"]}
    ],
    "land rover": [
        {"model": "Defender", "trims": ["S", "HSE", "V8", "OCTA"]},
        {"model": "Discovery", "trims": ["S", "Dynamic HSE"]},
        {"model": "Range Rover Sport", "trims": ["Dynamic SE", "Autobiography", "SV"]},
        {"model": "Range Rover Evoque", "trims": ["S", "Dynamic HSE"]}
    ],
    "mercedes-benz": [
        {"model": "A-Class", "trims": ["AMG Line", "A35", "A45 AMG"]},
        {"model": "C-Class", "trims": ["AMG Line", "C43", "C63 AMG"]},
        {"model": "E-Class", "trims": ["AMG Line", "E53", "E63 AMG"]},
        {"model": "S-Class", "trims": ["AMG Line", "S63 AMG"]},
        {"model": "CLA", "trims": ["AMG Line", "CLA35", "CLA45 AMG"]},
        {"model": "CLE", "trims": ["AMG Line", "CLE53 AMG"]},
        {"model": "GLC", "trims": ["AMG Line", "GLC43", "GLC63 AMG"]},
        {"model": "AMG GT", "trims": ["Premium", "Performance", "R"]}
    ],
    "mini": [
        {"model": "Cooper", "trims": ["Classic", "Exclusive", "John Cooper Works"]},
        {"model": "Aceman", "trims": ["Classic", "Exclusive", "JCW"]},
        {"model": "Countryman", "trims": ["Classic", "Exclusive", "John Cooper Works"]}
    ],
    "nissan": [
        {"model": "Juke", "trims": ["Acenta", "Tekna", "N-Sport"]},
        {"model": "Qashqai", "trims": ["Acenta Premium", "Tekna", "N-Design"]},
        {"model": "X-Trail", "trims": ["Tekna", "N-Trek"]},
        {"model": "Ariya", "trims": ["Advance", "Evolve", "Nismo"]}
    ],
    "peugeot": [
        {"model": "208", "trims": ["Active", "GT", "E-208"]},
        {"model": "308", "trims": ["Allure", "GT", "E-308"]},
        {"model": "3008", "trims": ["Allure", "GT", "E-3008"]},
        {"model": "5008", "trims": ["Allure", "GT", "E-5008"]}
    ],
    "renault": [
        {"model": "Clio", "trims": ["Evolution", "Esprit Alpine"]},
        {"model": "Captur", "trims": ["Evolution", "Esprit Alpine"]},
        {"model": "Scenic", "trims": ["Techno", "Esprit Alpine"]},
        {"model": "Rafale", "trims": ["Techno", "Esprit Alpine"]}
    ],
    "seat": [
        {"model": "Ibiza", "trims": ["SE", "FR"]},
        {"model": "Leon", "trims": ["SE", "FR"]},
        {"model": "Arona", "trims": ["SE", "FR"]},
        {"model": "Ateca", "trims": ["SE", "FR"]}
    ],
    "skoda": [
        {"model": "Fabia", "trims": ["SE Drive", "Monte Carlo"]},
        {"model": "Scala", "trims": ["SE", "Monte Carlo"]},
        {"model": "Octavia", "trims": ["SE Technology", "vRS"]},
        {"model": "Superb", "trims": ["SE Technology", "Laurin & Klement"]},
        {"model": "Kodiaq", "trims": ["SE", "vRS"]}
    ],
    "suzuki": [
        {"model": "Swift", "trims": ["Motion", "Ultra"]},
        {"model": "Vitara", "trims": ["Motion", "Ultra"]},
        {"model": "S-Cross", "trims": ["Motion", "Ultra"]}
    ],
    "toyota": [
        {"model": "Aygo X", "trims": ["Pure", "Edge"]},
        {"model": "Yaris", "trims": ["Icon", "GR Sport", "GR Yaris"]},
        {"model": "Corolla", "trims": ["Icon", "GR Sport"]},
        {"model": "Supra", "trims": ["Pro", "GR Supra"]},
        {"model": "GR86", "trims": ["Base"]}
    ],
    "vauxhall": [
        {"model": "Corsa", "trims": ["Design", "GS", "Ultimate", "Corsa Electric"]},
        {"model": "Astra", "trims": ["Design", "GS", "Ultimate", "GSe"]},
        {"model": "Mokka", "trims": ["Design", "GS", "Ultimate", "Mokka Electric"]},
        {"model": "Grandland", "trims": ["Design", "GS", "Ultimate"]}
    ],
    "volvo": [
        {"model": "EX30", "trims": ["Plus", "Ultra", "Twin Motor Performance"]},
        {"model": "XC40", "trims": ["Core", "Plus", "Ultimate", "EX40"]},
        {"model": "XC60", "trims": ["Core", "Plus", "Ultimate", "Polestar Engineered"]},
        {"model": "XC90", "trims": ["Core", "Plus", "Ultimate"]}
    ],
    "volkswagen": [
        {"model": "Polo", "trims": ["Life", "R-Line", "GTI"]},
        {"model": "Golf", "trims": ["Life", "GTI", "GTE", "R"]},
        {"model": "T-Roc", "trims": ["Life", "R-Line", "R"]},
        {"model": "Tiguan", "trims": ["Life", "R-Line"]},
        {"model": "Passat", "trims": ["Life", "R-Line"]},
        {"model": "Arteon", "trims": ["Elegance", "R-Line", "R"]},
        {"model": "ID.4", "trims": ["Life", "Style", "GTX"]},
        {"model": "ID.5", "trims": ["Style", "GTX"]}
    ],
    "tesla": [
        {"model": "Model 3", "trims": ["Rear-Wheel Drive", "Long Range", "Performance"]},
        {"model": "Model Y", "trims": ["Rear-Wheel Drive", "Long Range", "Performance"]},
        {"model": "Model S", "trims": ["Dual Motor", "Plaid"]},
        {"model": "Model X", "trims": ["Dual Motor", "Plaid"]}
    ]
}

def fetch_uk_market_data(make: str, model: str, trim: str, rows: int = 2) -> Dict[str, Any]:
    """ Queries live active configurations over exact specified variants """
    payload = {
        "api_key": API_KEY,
        "make": make,
        "model": model,
        "trim": trim,
        "rows": rows,
        "start": 0
    }
    try:
        response = requests.get(BASE_URL, params=payload, timeout=12)
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 403:
            print(f"    [!] 403 Blocked: Key credential fault or tier limit anomaly.")
            return {}
        return {}
    except Exception as e:
        print(f"    [!] Interruption fetching {make} {model}: {e}")
        return {}

def main():
    all_compiled_listings = []
    unique_ids = set()
    
    print("🚀 Initiating Grand Universal Performance Fleet Harvesting Sequence...")
    print(f"[*] Compiling output payload target destination: ./{OUTPUT_FILE}\n")

    for brand, components in EXPANDED_FLEET.items():
        print(f"\n🏭 Processing Manufacturer: {brand.upper()}")
        print("-" * 60)
        
        for item in components:
            model_name = item["model"]
            for trim_level in item["trims"]:
                print(f" 🔍 Requesting Pipeline -> {brand.upper()} {model_name} ({trim_level})")
                
                raw_data = fetch_uk_market_data(make=brand, model=model_name, trim=trim_level, rows=2)
                listings = raw_data.get("listings", [])
                
                new_count = 0
                for vehicle in listings:
                    listing_id = str(vehicle.get("id"))
                    if listing_id not in unique_ids:
                        unique_ids.add(listing_id)
                        all_compiled_listings.append(vehicle)
                        new_count += 1
                        
                if new_count > 0:
                    print(f"    ✅ Appended {new_count} unique assets to storage cache.")
                
                time.sleep(0.2)
                
    output_payload = {
        "num_found": len(all_compiled_listings),
        "listings": all_compiled_listings
    }
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output_payload, f, indent=2, ensure_ascii=False)
        
    print("\n" + "=" * 60)
    print("🎉 UNIVERSAL ENGINE PIPELINE EXECUTION TERMINATED")
    print(f"[✓] Final Local Archive Footprint: {len(all_compiled_listings)} real multi-spec configurations.")
    print(f"[✓] Target database successfully generated.")
    print("=" * 60)

if __name__ == "__main__":
    main()