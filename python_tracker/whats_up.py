"""What's over Chicago right now? Loads several Celestrak satellite groups and,
for each, reports how many are currently above the horizon and the highest few.

Run from inside python_tracker/:  .venv\\Scripts\\python.exe whats_up.py
"""
from skyfield.api import load, wgs84, EarthSatellite
from tle_manager import TLEManager

LAT, LON, ALT_M = 41.8781, -87.6298, 181.0

# A tour of satellite families. (group name, friendly description)
GROUPS = [
    ("stations", "Crewed / space stations (incl. ISS)"),
    ("visual",   "Brightest objects — easiest to see by eye"),
    ("amateur",  "Ham-radio satellites (very N4HY!)"),
    ("noaa",     "NOAA weather satellites"),
    ("gps-ops",  "GPS navigation constellation"),
    ("starlink", "SpaceX Starlink internet megaconstellation"),
]

mgr = TLEManager()
ts = load.timescale()
t = ts.now()
chicago = wgs84.latlon(LAT, LON, elevation_m=ALT_M)

print(f"\nWhat's over Chicago at {t.utc_strftime('%Y-%m-%d %H:%M:%S UTC')}\n" + "=" * 60)

for group, desc in GROUPS:
    tles = mgr.load_groups(group)
    above = []  # (name, elevation_deg, azimuth_deg)
    for tle in tles:
        try:
            sat = EarthSatellite(tle["line1"], tle["line2"], tle["name"], ts)
            el, az, _ = (sat - chicago).at(t).altaz()
            if el.degrees > 0:
                above.append((tle["name"], el.degrees, az.degrees))
        except Exception:
            continue  # skip any malformed element set
    above.sort(key=lambda x: x[1], reverse=True)

    print(f"\n{group:10s}  {desc}")
    print(f"   loaded {len(tles):5d} satellites  |  {len(above):4d} above the horizon now")
    for name, el, az in above[:3]:
        print(f"      ^ {name[:24]:24s}  el {el:5.1f}deg  az {az:5.1f}deg")

print("\n" + "=" * 60)
print("Tip: 'el' = degrees above horizon (90 = straight up). 'az' = compass bearing.")
