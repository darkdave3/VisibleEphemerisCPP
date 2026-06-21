"""Quick smoke test: download orbital data, find the ISS, and compute where it
is in the sky over Chicago right now. Uses Bob's TLEManager + Skyfield directly.

Run from inside python_tracker/ with the venv:  .venv\\Scripts\\python.exe smoke_test.py
"""
import datetime
from skyfield.api import load, wgs84, EarthSatellite
from tle_manager import TLEManager

# --- Observer: Chicago, IL ---
LAT, LON, ALT_M = 41.8781, -87.6298, 181.0

# 1. Download the "stations" group (contains the ISS) via Bob's TLE manager.
mgr = TLEManager()
tles = mgr.load_groups("stations")
print(f"\nLoaded {len(tles)} TLEs from the 'stations' group.")

# 2. Find the ISS in that list.
iss_tle = next((t for t in tles if "ISS" in t["name"].upper()), None)
if iss_tle is None:
    raise SystemExit("Could not find the ISS in the stations group.")
print(f"Found: {iss_tle['name']}")

# 3. Build a Skyfield satellite from the two TLE lines, and a ground site.
ts = load.timescale()
sat = EarthSatellite(iss_tle["line1"], iss_tle["line2"], iss_tle["name"], ts)
chicago = wgs84.latlon(LAT, LON, elevation_m=ALT_M)

# 4. Compute the look angle (azimuth/elevation) from Chicago to the ISS NOW.
t = ts.now()
topocentric = (sat - chicago).at(t)
el, az, dist = topocentric.altaz()

# 5. Where is the ISS over the Earth (sub-satellite point) and how fast/high?
geo = sat.at(t)
subpoint = wgs84.subpoint(geo)

print(f"\n--- ISS right now ({datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M:%S} UTC) ---")
print(f"  Over the ground at:  lat {subpoint.latitude.degrees:7.2f}, lon {subpoint.longitude.degrees:8.2f}")
print(f"  Altitude above Earth: {subpoint.elevation.km:7.1f} km")
print(f"  From Chicago:  azimuth {az.degrees:6.1f}deg, elevation {el.degrees:6.1f}deg, range {dist.km:8.1f} km")
if el.degrees > 0:
    print("  >> It is ABOVE your horizon right now!")
else:
    print("  >> Below the horizon right now (on the other side of the Earth or not yet risen).")
print("\nSmoke test OK: network + Skyfield + SGP4 all working.")
