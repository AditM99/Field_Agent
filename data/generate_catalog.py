"""
Generate 500 synthetic parts catalog entries and save to data/parts_catalog.json.
Run once: python data/generate_catalog.py
"""

import json
import random
import os

random.seed(42)

# ── Category definitions ──────────────────────────────────────────────────────

CATEGORIES = {
    "Hydraulic Systems": {
        "parts": [
            ("Hydraulic Pump Seal Kit", "Seal kit for high-pressure hydraulic pumps rated up to 5000 PSI"),
            ("Hydraulic Pump Assembly", "Complete hydraulic pump unit with integrated pressure relief valve"),
            ("Hydraulic Control Valve", "Directional control valve for hydraulic circuit routing"),
            ("Hydraulic Cylinder Rebuild Kit", "Piston, rod seals, and wiper seals for hydraulic cylinders"),
            ("Hydraulic Filter Element", "High-capacity 10-micron return-line filter element"),
            ("Hydraulic Accumulator", "Bladder-type hydraulic accumulator for pressure dampening"),
            ("Hydraulic Hose Assembly", "High-pressure braided hydraulic hose with SAE fittings"),
            ("Pressure Relief Valve", "Adjustable pilot-operated pressure relief valve 0–5000 PSI"),
            ("Hydraulic Oil Cooler", "Plate-and-frame hydraulic oil cooler for thermal management"),
            ("Hydraulic Reservoir Cap", "Vented filler/breather cap with integrated strainer"),
        ],
        "symptoms": ["cavitation", "pressure drop", "fluid leak", "slow operation", "overheating", "noise from pump", "erratic cylinder movement", "pressure spike"],
        "equipment": ["Caterpillar 320", "Komatsu PC200", "John Deere 844", "Unit 47", "Volvo EC220", "Hitachi ZX200"],
    },
    "Electrical": {
        "parts": [
            ("Main Control Module (ECM)", "Engine control module with CAN-bus integration and fault logging"),
            ("Alternator Assembly", "High-output 160A alternator for heavy equipment electrical systems"),
            ("Starter Motor", "Heavy-duty gear-reduction starter motor for diesel engines"),
            ("Wiring Harness — Main", "Complete main wiring harness with weather-sealed connectors"),
            ("Relay Block Assembly", "Fused relay block with 12-slot capacity and DIN rail mount"),
            ("Battery Isolator Switch", "200A manual battery isolation switch with key lock"),
            ("Glow Plug Set", "Set of 4 ceramic glow plugs for cold-start diesel ignition"),
            ("Voltage Regulator", "Electronic voltage regulator for 12/24V charging systems"),
            ("Fuse Panel Assembly", "Complete fuse panel with blade fuses and integrated bus bar"),
            ("Display Panel", "Multifunction digital display for system monitoring and fault codes"),
        ],
        "symptoms": ["no start", "electrical fault code", "battery drain", "intermittent power loss", "burnt wiring smell", "charging failure", "display blank", "CAN bus error"],
        "equipment": ["Caterpillar 320", "JLG 1200SJP", "Genie Z-80", "Unit 22", "Terex AC100", "Liebherr LTM1100"],
    },
    "Pneumatics": {
        "parts": [
            ("Air Compressor Assembly", "Twin-cylinder reciprocating air compressor with integral unloader"),
            ("Pneumatic Control Valve — 5/2", "5-port 2-position solenoid-operated directional control valve"),
            ("Air Filter/Regulator/Lubricator", "FRL unit with 5-micron filter, 0–150 PSI regulator, and oil mist lubricator"),
            ("Pneumatic Cylinder — Double Acting", "Double-acting pneumatic cylinder 50mm bore, 200mm stroke"),
            ("Air Dryer Desiccant Cartridge", "Dual-tower desiccant air dryer cartridge for moisture removal"),
            ("Pressure Switch", "SPDT pressure switch adjustable 10–150 PSI with NPT port"),
            ("Safety Relief Valve", "Spring-loaded safety relief valve ASME-rated 200 PSI"),
            ("Quick-Connect Coupler Set", "Industrial pneumatic quick-connect coupler and plug set"),
            ("Airline Tubing — 10mm", "Polyurethane pneumatic tubing 10mm OD × 50m coil"),
            ("Muffler/Silencer", "Exhaust muffler for pneumatic valve exhaust noise reduction"),
        ],
        "symptoms": ["air leak", "slow actuation", "pressure loss", "moisture in lines", "valve sticking", "cylinder drift", "compressor not building pressure", "safety valve venting"],
        "equipment": ["Atlas Copco GA55", "Ingersoll Rand UP6", "Unit 33", "Parker Hannifin P1D", "Festo DSBC"],
    },
    "Drive Systems": {
        "parts": [
            ("Drive Shaft Assembly", "Heavy-duty propeller shaft with universal joints and slip yoke"),
            ("Final Drive Motor", "Hydraulic travel motor for track drive final drive assembly"),
            ("Transfer Case Seal Kit", "Complete seal and bearing kit for transfer case overhaul"),
            ("Differential Assembly", "Front/rear differential assembly with limited-slip capability"),
            ("Track Drive Sprocket", "Forged steel drive sprocket for rubber/steel track systems"),
            ("Drive Belt — Primary", "Heavy-duty V-belt for primary drive power transmission"),
            ("Coupling Assembly", "Flexible jaw coupling for motor-to-gearbox connection"),
            ("Gearbox Rebuild Kit", "Bearings, seals, and shims kit for gearbox overhaul"),
            ("Torque Converter", "Lock-up torque converter for automatic transmission systems"),
            ("Output Shaft Bearing", "Tapered roller bearing for output shaft side load support"),
        ],
        "symptoms": ["vibration", "grinding noise", "loss of drive", "slipping", "overheating gearbox", "oil leak from differential", "track coming off", "jerky movement"],
        "equipment": ["Caterpillar D6", "Komatsu D51", "Unit 47", "John Deere 850", "Volvo A40G", "Doosan DX300"],
    },
    "Cooling": {
        "parts": [
            ("Radiator Core Assembly", "Aluminum bar-and-plate radiator core for engine coolant cooling"),
            ("Water Pump Assembly", "Centrifugal coolant pump with mechanical seal and impeller"),
            ("Thermostat — 82°C", "Wax-element thermostat for engine operating temperature control"),
            ("Coolant Temperature Sensor", "NTC thermistor coolant temperature sensor 1/8 NPT"),
            ("Fan Clutch Assembly", "Hydraulic fan drive clutch with thermostatic control"),
            ("Expansion Tank", "Pressurized coolant expansion/overflow reservoir with cap"),
            ("Radiator Hose Kit", "Upper and lower silicone coolant hose set with clamps"),
            ("Intercooler Assembly", "Air-to-air charge air cooler for turbocharged diesel engines"),
            ("Oil Cooler Element", "Engine oil-to-coolant heat exchanger element"),
            ("Coolant Flush Kit", "Two-part chemical coolant system flush and conditioner"),
        ],
        "symptoms": ["overheating", "coolant leak", "white smoke from exhaust", "temperature gauge high", "steam from engine bay", "coolant in oil", "fan not engaging", "low coolant level"],
        "equipment": ["Caterpillar C9", "Cummins QSB6.7", "Unit 15", "John Deere PowerTech", "Volvo D13", "Perkins 1104"],
    },
    "Filtration": {
        "parts": [
            ("Engine Oil Filter", "Spin-on full-flow engine oil filter, heavy-duty rating"),
            ("Fuel Filter Primary", "Primary water-separating fuel filter with drain valve"),
            ("Fuel Filter Secondary", "Secondary fine-filtration fuel filter 2-micron rating"),
            ("Air Filter Element — Primary", "Radial seal primary air filter element"),
            ("Air Filter Element — Safety", "Inner safety/secondary air filter element"),
            ("Hydraulic Return Filter", "High-flow hydraulic return line filter element 10-micron"),
            ("Transmission Oil Filter", "Full-flow transmission fluid filter with bypass valve"),
            ("Crankcase Ventilation Filter", "Coalescing crankcase breather filter element"),
            ("DEF/AdBlue Filter", "Diesel exhaust fluid filter for SCR aftertreatment systems"),
            ("Cabin Air Filter", "HVAC cabin air filter with activated carbon layer"),
        ],
        "symptoms": ["clogged filter warning", "reduced flow", "contaminated fluid", "engine performance loss", "excessive filter bypass", "dirty exhaust", "filter indicator light", "oil pressure drop"],
        "equipment": ["Caterpillar 320", "Komatsu PC200", "John Deere 644", "All Diesel Equipment", "Unit 47", "Unit 33"],
    },
    "Sensors": {
        "parts": [
            ("Pressure Transducer — 0-500 PSI", "Stainless steel pressure transducer 4-20mA output, IP67"),
            ("Temperature Sensor — Exhaust", "K-type thermocouple exhaust gas temperature sensor"),
            ("Level Sensor — Ultrasonic", "Ultrasonic non-contact liquid level sensor 4-20mA"),
            ("RPM/Speed Sensor", "Magnetic pickup speed sensor for engine and driveline RPM"),
            ("Position Sensor — Linear", "Linear potentiometric position sensor 0-500mm stroke"),
            ("Proximity Sensor — Inductive", "Inductive proximity sensor NPN 10-30VDC, M18 housing"),
            ("Tilt/Inclinometer Sensor", "Dual-axis tilt sensor ±60° range with CAN output"),
            ("Flow Meter — Hydraulic", "Oval gear hydraulic flow meter 10–100 L/min"),
            ("Oxygen Sensor (Lambda)", "Wideband lambda oxygen sensor for emissions control"),
            ("Vibration Sensor", "Piezoelectric accelerometer for bearing and machinery health monitoring"),
        ],
        "symptoms": ["false readings", "sensor fault code", "erratic gauge", "calibration drift", "signal loss", "intermittent sensor output", "out-of-range reading", "CAN bus timeout"],
        "equipment": ["All equipment", "Unit 22", "Unit 47", "Unit 33", "Industrial PLC systems", "Mobile machinery"],
    },
    "Structural": {
        "parts": [
            ("Bucket Pin and Bushing Kit", "Hardened excavator bucket pin and bronze bushing set"),
            ("Track Shoe Assembly", "Triple-grouser steel track shoe for excavator undercarriage"),
            ("Boom Cylinder Pin Kit", "High-strength steel pin set for boom and arm cylinders"),
            ("Counterweight Assembly", "Cast iron counterweight for excavator stability"),
            ("Undercarriage Roller — Bottom", "Sealed and lubricated bottom track roller"),
            ("Idler Assembly — Front", "Front idler with recoil spring for track tension control"),
            ("Wear Plate Kit", "Hardox 400 wear plates for bucket and blade cutting edges"),
            ("Attachment Coupler", "Hydraulic quick coupler for attachment changes"),
            ("Cab Mount Isolator Kit", "Rubber-bonded cab isolation mount set"),
            ("Tilt Cylinder Assembly", "Blade tilt cylinder assembly for dozer and grader applications"),
        ],
        "symptoms": ["wear", "cracking", "loose pin", "track derailment", "excessive play", "structural damage", "attachment not locking", "cab vibration", "cutting edge worn", "undercarriage noise"],
        "equipment": ["Caterpillar 320", "Komatsu PC200", "Caterpillar D6", "John Deere 850", "Unit 47", "Volvo EC220"],
    },
}

AVAILABILITY = ["In Stock", "In Stock", "In Stock", "Low Stock", "On Order"]

def generate_sku(category_abbrev: str, index: int) -> str:
    abbrevs = {
        "Hydraulic Systems": "HYD",
        "Electrical": "ELC",
        "Pneumatics": "PNM",
        "Drive Systems": "DRV",
        "Cooling": "CLG",
        "Filtration": "FLT",
        "Sensors": "SNS",
        "Structural": "STR",
    }
    prefix = abbrevs.get(category_abbrev, "GEN")
    return f"{prefix}-{1000 + index:04d}"


def generate_catalog() -> list[dict]:
    catalog = []
    sku_index = 0

    # Each category gets roughly 500/8 ≈ 62–63 entries
    target_total = 500
    categories = list(CATEGORIES.keys())
    base_per_cat = target_total // len(categories)
    remainder = target_total % len(categories)

    for cat_idx, category in enumerate(categories):
        cat_data = CATEGORIES[category]
        parts_pool = cat_data["parts"]
        symptoms_pool = cat_data["symptoms"]
        equipment_pool = cat_data["equipment"]

        count = base_per_cat + (1 if cat_idx < remainder else 0)

        for i in range(count):
            base_part = parts_pool[i % len(parts_pool)]
            name_base, desc_base = base_part

            # Add variant suffix so names are unique
            variant = i // len(parts_pool)
            name = name_base if variant == 0 else f"{name_base} (Variant {variant})"

            # Randomize specs in description
            desc = desc_base + f" — OEM-grade quality, lot {random.randint(1000,9999)}."

            # Pick 2–4 symptoms
            num_symptoms = random.randint(2, 4)
            symptoms = random.sample(symptoms_pool, min(num_symptoms, len(symptoms_pool)))

            # Pick 2–4 equipment
            num_equip = random.randint(2, 4)
            equip = random.sample(equipment_pool, min(num_equip, len(equipment_pool)))

            avail = random.choice(AVAILABILITY)
            lead_time = 0 if avail == "In Stock" else (3 if avail == "Low Stock" else random.randint(5, 21))
            price = round(random.uniform(12.50, 1850.00), 2)

            catalog.append({
                "sku": generate_sku(category, sku_index),
                "name": name,
                "category": category,
                "description": desc,
                "compatible_equipment": equip,
                "symptoms_addressed": symptoms,
                "price_usd": price,
                "availability": avail,
                "lead_time_days": lead_time,
            })
            sku_index += 1

    return catalog


if __name__ == "__main__":
    out_path = os.path.join(os.path.dirname(__file__), "parts_catalog.json")
    catalog = generate_catalog()
    with open(out_path, "w") as f:
        json.dump(catalog, f, indent=2)
    print(f"Generated {len(catalog)} parts -> {out_path}")
