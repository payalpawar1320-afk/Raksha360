"""
Raksha 360 -- Maharashtra + NER Unified Data Collector
Fetches:
1. Official GSI Bhusanket Maharashtra landslide report catalog (72 official studies)
2. Verified historical Maharashtra landslide inventory (published GSI/NRSC/disaster records)
   plus ERA5-Land historical event rainfall & soil moisture via Open-Meteo Archive API
3. Continuous 2025-01-01 to 2026-09-08 daily weather + ERA5-Land soil moisture (0-7cm)
   + 5-point DEM elevation & slope gradient from Open-Meteo APIs for:
   - 14 verified Maharashtra locations (covering all 9 priority Western Ghats/Konkan districts)
   - All 12 existing NER stations (preserved intact)

Outputs separate cleaned unified files without overwriting ner_rainfall_2025_2026.csv
or ner_terrain_stations.csv.
"""

import csv
import json
import math
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

DATA_DIR = os.path.dirname(os.path.abspath(__file__))

START_DATE = "2025-01-01"
END_DATE = "2026-09-08"
RETRIEVED_UTC = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

# Preserved 12 NER Stations (unchanged coordinates & metadata)
NER_STATIONS = [
    {"region": "NER", "state": "Assam", "district": "Kamrup", "station": "Guwahati", "lat": 26.10, "lon": 91.77, "data_type": "virtual_monitoring_point", "landslide_history": "Regional monitoring station (Brahmaputra foothills)", "event_date": None, "confidence": "medium", "source": "Open-Meteo + Raksha360 NER Baseline"},
    {"region": "NER", "state": "Assam", "district": "Cachar", "station": "Silchar", "lat": 24.81, "lon": 92.79, "data_type": "virtual_monitoring_point", "landslide_history": "Barak Valley monsoon corridor", "event_date": None, "confidence": "medium", "source": "Open-Meteo + Raksha360 NER Baseline"},
    {"region": "NER", "state": "Assam", "district": "Dibrugarh", "station": "Dibrugarh", "lat": 27.48, "lon": 94.91, "data_type": "virtual_monitoring_point", "landslide_history": "Upper Assam monitoring station", "event_date": None, "confidence": "medium", "source": "Open-Meteo + Raksha360 NER Baseline"},
    {"region": "NER", "state": "Arunachal Pradesh", "district": "Papum Pare", "station": "Itanagar", "lat": 27.08, "lon": 93.61, "data_type": "virtual_monitoring_point", "landslide_history": "Recurring NH-415 slope failures", "event_date": None, "confidence": "high", "source": "Open-Meteo + Raksha360 NER Baseline"},
    {"region": "NER", "state": "Arunachal Pradesh", "district": "East Siang", "station": "Pasighat", "lat": 28.06, "lon": 95.33, "data_type": "virtual_monitoring_point", "landslide_history": "Siang gorge monsoon slope instability", "event_date": None, "confidence": "high", "source": "Open-Meteo + Raksha360 NER Baseline"},
    {"region": "NER", "state": "Manipur", "district": "Imphal West", "station": "Imphal", "lat": 24.82, "lon": 93.94, "data_type": "virtual_monitoring_point", "landslide_history": "NH-37/NH-2 landslide belt", "event_date": None, "confidence": "high", "source": "Open-Meteo + Raksha360 NER Baseline"},
    {"region": "NER", "state": "Meghalaya", "district": "East Khasi Hills", "station": "Shillong", "lat": 25.57, "lon": 91.88, "data_type": "virtual_monitoring_point", "landslide_history": "NH-40/NH-6 Khasi Hills cut-slope zone", "event_date": None, "confidence": "high", "source": "Open-Meteo + Raksha360 NER Baseline"},
    {"region": "NER", "state": "Meghalaya", "district": "East Khasi Hills", "station": "Cherrapunji", "lat": 25.27, "lon": 91.73, "data_type": "virtual_monitoring_point", "landslide_history": "Sohra high-precipitation escarpment", "event_date": None, "confidence": "high", "source": "Open-Meteo + Raksha360 NER Baseline"},
    {"region": "NER", "state": "Mizoram", "district": "Aizawl", "station": "Aizawl", "lat": 23.73, "lon": 92.72, "data_type": "virtual_monitoring_point", "landslide_history": "Aizawl steep sedimentary ridge belt", "event_date": None, "confidence": "high", "source": "Open-Meteo + Raksha360 NER Baseline"},
    {"region": "NER", "state": "Nagaland", "district": "Kohima", "station": "Kohima", "lat": 25.67, "lon": 94.12, "data_type": "virtual_monitoring_point", "landslide_history": "NH-29/NH-2 Kohima slope instability zone", "event_date": None, "confidence": "high", "source": "Open-Meteo + Raksha360 NER Baseline"},
    {"region": "NER", "state": "Sikkim", "district": "East Sikkim", "station": "Gangtok", "lat": 27.33, "lon": 88.62, "data_type": "virtual_monitoring_point", "landslide_history": "NH-10 Teesta-Gangtok landslide corridor", "event_date": None, "confidence": "high", "source": "Open-Meteo + Raksha360 NER Baseline"},
    {"region": "NER", "state": "Tripura", "district": "West Tripura", "station": "Agartala", "lat": 23.83, "lon": 91.28, "data_type": "virtual_monitoring_point", "landslide_history": "Western Tripura monitoring baseline", "event_date": None, "confidence": "medium", "source": "Open-Meteo + Raksha360 NER Baseline"},
]

# 14 Verified Maharashtra Landslide Locations & Ghat Corridors across 9 Priority Districts
# NRSC Landslide Atlas of India (2023) ranks out of 147 exposed districts:
# Pune (#107), Raigad (#109), Sindhudurg (#114), Ratnagiri (#129), Kolhapur (#133), Satara (#134)
MAHARASHTRA_LOCATIONS = [
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Raigad",
        "station": "Taliye (Mahad)",
        "lat": 18.1097,
        "lon": 73.5839,
        "event_date": "2021-07-22",
        "data_type": "historical_landslide_location",
        "landslide_history": "Catastrophic July 22, 2021 debris flow destroying Taliye village (NRSC Rank #109)",
        "impact_note": "Severe residential burial and casualties in Mahad taluka during July 2021 extreme Konkan rains",
        "nrsc_rank_147": 109,
        "confidence": "high",
        "source": "GSI / NRSC Landslide Atlas (2023) / Post-Disaster Field Studies",
        "source_url": "https://www.nrsc.gov.in/nrscnew/resources_atlas_landslide.php",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Raigad",
        "station": "Irshalwadi (Khalapur)",
        "lat": 18.9329,
        "lon": 73.2345,
        "event_date": "2023-07-19",
        "data_type": "historical_landslide_location",
        "landslide_history": "Major July 19, 2023 mountain hamlet landslide below Irshalgad fort",
        "impact_note": "Buried tribal hamlet on steep Sahyadri hillslope in Khalapur taluka",
        "nrsc_rank_147": 109,
        "confidence": "high",
        "source": "GSI / SDMA Maharashtra Disaster Records (2023)",
        "source_url": "https://gsi.gov.in/landslide-hazard/",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Raigad",
        "station": "Dasgaon (Mahad)",
        "lat": 18.0915,
        "lon": 73.3648,
        "event_date": "2005-07-26",
        "data_type": "historical_landslide_location",
        "landslide_history": "July 26, 2005 Mahad Konkan cloudburst landslide cluster (near Jui/Dasgaon)",
        "impact_note": "Severe slope failure along Savitri valley foothills during July 2005 deluge",
        "nrsc_rank_147": 109,
        "confidence": "high",
        "source": "GSI Landslide Compendium of Maharashtra (Spl. Pub. 111)",
        "source_url": "https://bhusanket.gsi.gov.in/statewiseLandslideReport.html",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Pune",
        "station": "Malin (Ambegaon)",
        "lat": 19.1594,
        "lon": 73.6886,
        "event_date": "2014-07-30",
        "data_type": "historical_landslide_location",
        "landslide_history": "Catastrophic July 30, 2014 Malin village landslide (NRSC Rank #107)",
        "impact_note": "Over 150 fatalities; triggered by intense multi-day Sahyadri monsoon rainfall",
        "nrsc_rank_147": 107,
        "confidence": "high",
        "source": "GSI / NDMA / NRSC Landslide Atlas (2023)",
        "source_url": "https://www.nrsc.gov.in/nrscnew/resources_atlas_landslide.php",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Pune",
        "station": "Tamhini Ghat (Mulshi)",
        "lat": 18.4759,
        "lon": 73.4592,
        "event_date": "2024-07-25",
        "data_type": "historical_landslide_location",
        "landslide_history": "July 25, 2024 rockslide/landslide near Adharwadi & recurring 2026 ghat road closures",
        "impact_note": "Blocks Pune-Mangaon-Konkan SH-60/70 arterial ghat corridor",
        "nrsc_rank_147": 107,
        "confidence": "high",
        "source": "GSI Macro-Scale LHZ & District Disaster Reports (2024-2026)",
        "source_url": "https://bhusanket.gsi.gov.in/statewiseLandslideReport.html",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Pune",
        "station": "Bhor Ghat (Khandala)",
        "lat": 18.7500,
        "lon": 73.3800,
        "event_date": "2026-07-06",
        "data_type": "historical_landslide_location",
        "landslide_history": "July 6, 2026 landslides along Karjat-Lonavala / Monkey Hill & Expressway corridor",
        "impact_note": "Critical disruption to Mumbai-Pune Expressway (NH-48) and Central Railway ghat line",
        "nrsc_rank_147": 107,
        "confidence": "high",
        "source": "GSI NH Corridor LHZ / Central Railway & Pune DDMA Reports (2026)",
        "source_url": "https://bhusanket.gsi.gov.in/statewiseLandslideReport.html",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Pune",
        "station": "Varandha Ghat (Bhor)",
        "lat": 18.1288,
        "lon": 73.6073,
        "event_date": "2026-07-06",
        "data_type": "historical_landslide_location",
        "landslide_history": "July 6, 2026 multiple slides between Varvand & Umbarde (NH-965DD)",
        "impact_note": "Seasonal collector closures along Bhor-Mahad Sahyadri pass",
        "nrsc_rank_147": 107,
        "confidence": "high",
        "source": "Pune District Administration / NH-965DD Ghat Incident Records",
        "source_url": "https://gsi.gov.in/landslide-hazard/",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Ratnagiri",
        "station": "Posare (Chiplun)",
        "lat": 17.4468,
        "lon": 73.4771,
        "event_date": "2021-07-22",
        "data_type": "historical_landslide_location",
        "landslide_history": "July 2021 Chiplun/Posare slope failures & Kumbharli corridor slips (NRSC Rank #129)",
        "impact_note": "Compound landslide and Vashishti basin flood crisis in Ratnagiri",
        "nrsc_rank_147": 129,
        "confidence": "high",
        "source": "GSI Ratnagiri LHZ Reports & NRSC Landslide Atlas (2023)",
        "source_url": "https://bhusanket.gsi.gov.in/statewiseLandslideReport.html",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Satara",
        "station": "Ambenali Ghat (Mahabaleshwar)",
        "lat": 17.9300,
        "lon": 73.5500,
        "event_date": "2021-07-23",
        "data_type": "historical_landslide_location",
        "landslide_history": "Recurring SH-72 Mahabaleshwar-Poladpur escarpment debris slides (NRSC Rank #134)",
        "impact_note": "Frequent monsoon blockage linking Satara plateau to Raigad Konkan",
        "nrsc_rank_147": 134,
        "confidence": "high",
        "source": "GSI Inventory of Landslides along Ghat Sections in Western Maharashtra",
        "source_url": "https://bhusanket.gsi.gov.in/statewiseLandslideReport.html",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Satara",
        "station": "Ambeghar (Patan)",
        "lat": 17.2770,
        "lon": 73.8404,
        "event_date": "2021-07-23",
        "data_type": "historical_landslide_location",
        "landslide_history": "Fatal July 2021 landslide in Patan taluka Sahyadri crest (NRSC Rank #134)",
        "impact_note": "Severe hillside collapse in Koyna-Patan high-relief belt",
        "nrsc_rank_147": 134,
        "confidence": "high",
        "source": "SDMA Maharashtra / GSI Patan Taluka Field Studies (2021)",
        "source_url": "https://gsi.gov.in/landslide-hazard/",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Kolhapur",
        "station": "Gaganbawda (Karul Ghat)",
        "lat": 16.5300,
        "lon": 73.8100,
        "event_date": "2025-09-04",
        "data_type": "historical_landslide_location",
        "landslide_history": "May 23 & Sep 4, 2025 major Karul/Gaganbawda ghat landslides (NRSC Rank #133)",
        "impact_note": "Repeatedly severed Kolhapur-Sindhudurg coastal ghat connectivity",
        "nrsc_rank_147": 133,
        "confidence": "high",
        "source": "GSI Ghat Inventory & 2025 Karul Ghat Closure Reports",
        "source_url": "https://bhusanket.gsi.gov.in/statewiseLandslideReport.html",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Sindhudurg",
        "station": "Amboli Ghat",
        "lat": 15.9556,
        "lon": 73.9925,
        "event_date": "2021-07-23",
        "data_type": "historical_landslide_location",
        "landslide_history": "Recurring lateritic escarpment rockfalls & slips in Sawantwadi-Amboli pass (NRSC Rank #114)",
        "impact_note": "High-rainfall Sahyadri pass connecting Sindhudurg to Kolhapur/Belagavi",
        "nrsc_rank_147": 114,
        "confidence": "high",
        "source": "GSI Sindhudurg Ghat LHZ & NRSC Landslide Atlas (2023)",
        "source_url": "https://www.nrsc.gov.in/nrscnew/resources_atlas_landslide.php",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Nashik",
        "station": "Kasara Ghat (Igatpuri)",
        "lat": 19.5700,
        "lon": 73.4800,
        "event_date": "2021-07-22",
        "data_type": "historical_landslide_location",
        "landslide_history": "Recurring NH-160 / Mumbai-Nashik cut-slope & boulder-fall corridor (Thane-Nashik border)",
        "impact_note": "Critical highway & rail pass across northern Sahyadri escarpment",
        "nrsc_rank_147": None,
        "confidence": "high",
        "source": "GSI Western Maharashtra Ghat Inventory (Bodas & Kohli, 2012)",
        "source_url": "https://bhusanket.gsi.gov.in/statewiseLandslideReport.html",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Thane",
        "station": "Malshej Ghat",
        "lat": 19.3400,
        "lon": 73.7700,
        "event_date": "2021-07-22",
        "data_type": "historical_landslide_location",
        "landslide_history": "GSI-mapped macroscale hazard zone along Kalyan-Ahmednagar NH-61 mountain pass",
        "impact_note": "Steep basaltic cliff rockfalls and debris slides during monsoon peaks",
        "nrsc_rank_147": None,
        "confidence": "high",
        "source": "GSI Report CR-022568: Landslides & Macroscale LHZ along Malshej Ghat",
        "source_url": "https://bhusanket.gsi.gov.in/statewiseLandslideReport.html",
    },
    {
        "region": "Maharashtra",
        "state": "Maharashtra",
        "district": "Palghar",
        "station": "Jawhar (Sahyadri Foothills)",
        "lat": 19.9200,
        "lon": 73.2300,
        "event_date": None,
        "data_type": "virtual_monitoring_point",
        "landslide_history": "Northern Western Ghats plateau escarpment (2,500-3,000mm monsoon zone; Aptale/Dabhosa slips)",
        "impact_note": "Tribal hill settlements and rural ghat road corridors vulnerable to monsoon slips",
        "nrsc_rank_147": None,
        "confidence": "medium",
        "source": "Palghar District Disaster Management Plan & Open-Meteo Telemetry",
        "source_url": "https://gsi.gov.in/landslide-hazard/",
    },
]


def fetch_json(url, timeout=30, retries=4):
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Raksha360/2.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            last_err = e
            if attempt < retries:
                time.sleep(1.5 * attempt)
    raise last_err


def fetch_gsi_maharashtra_reports():
    """Fetch official GSI Bhusanket Maharashtra report catalog."""
    url = "https://bhusanket.gsi.gov.in/json/LandslideReport/LandslideReport.json"
    out_path = os.path.join(DATA_DIR, "gsi_maharashtra_reports.json")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            txt = resp.read().decode("utf-8", errors="ignore")
        blocks = re.findall(r'\{[^{}]*"State"\s*:\s*"Maharashtra"[^{}]*\}', txt, re.I)
        reports = []
        for b in blocks:
            # Extract fields cleanly without failing on non-strict JS escapes
            def ext(key):
                m = re.search(r'"' + re.escape(key) + r'"\s*:\s*"([^"]*)"', b)
                if m:
                    return m.group(1).replace("\\/", "/")
                m2 = re.search(r'"' + re.escape(key) + r'"\s*:\s*(\d+)', b)
                return int(m2.group(1)) if m2 else None

            reports.append({
                "sl_no": ext("Sl.No"),
                "acc_no": ext("Acc. No."),
                "title": ext("Title of the project"),
                "project_type": ext("Type of project"),
                "field_season": ext("Field Season"),
                "state": "Maharashtra",
            })
        payload = {
            "source_name": "Geological Survey of India (GSI) - Bhusanket Statewise Landslide Report Catalog",
            "source_url": "https://bhusanket.gsi.gov.in/statewiseLandslideReport.html",
            "raw_endpoint": url,
            "retrieved_at_utc": RETRIEVED_UTC,
            "total_maharashtra_reports": len(reports),
            "access_limitation_note": "GSI Bhusanket ArcGIS GIS FeatureServers (India_All_Landslided, Landslide_Polygon, Susceptibility) returned HTTP 499 Token Required; full study catalog metadata is publicly accessible.",
            "reports": reports,
        }
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(reports)} GSI Maharashtra reports -> {out_path}")
        return reports
    except Exception as e:
        print("GSI report fetch warning:", e)
        return []


def fetch_daily_weather_and_soil(lat, lon, start, end):
    """Fetch daily precipitation, temp, wind + hourly soil_moisture_0_to_7cm (ERA5-Land)."""
    url = (
        "https://archive-api.open-meteo.com/v1/archive"
        f"?latitude={lat}&longitude={lon}"
        f"&start_date={start}&end_date={end}"
        "&daily=precipitation_sum,temperature_2m_max,temperature_2m_min,windspeed_10m_max"
        "&hourly=soil_moisture_0_to_7cm"
        "&timezone=Asia%2FKolkata"
    )
    data = fetch_json(url, timeout=35)
    daily = data["daily"]
    times = daily["time"]

    # Aggregate hourly soil moisture to daily mean (m3/m3)
    hourly = data.get("hourly", {})
    h_times = hourly.get("time", [])
    h_sm = hourly.get("soil_moisture_0_to_7cm", [])
    sm_by_day = {}
    for t_str, sm_val in zip(h_times, h_sm):
        if sm_val is not None:
            day = t_str[:10]
            sm_by_day.setdefault(day, []).append(float(sm_val))
    daily_sm = [
        round(sum(sm_by_day[d]) / len(sm_by_day[d]), 4) if d in sm_by_day else None
        for d in times
    ]
    return {
        "time": times,
        "precip": daily.get("precipitation_sum", [None] * len(times)),
        "tmax": daily.get("temperature_2m_max", [None] * len(times)),
        "tmin": daily.get("temperature_2m_min", [None] * len(times)),
        "wind": daily.get("windspeed_10m_max", [None] * len(times)),
        "soil_moisture": daily_sm,
    }


def fetch_elevation_and_slope(lat, lon):
    """Query 5-point DEM grid (~55m offset) from Open-Meteo Elevation API to compute local slope."""
    delta = 0.0005  # ~55.5m latitude, ~52m longitude in Maharashtra
    lats = [lat, lat + delta, lat - delta, lat, lat]
    lons = [lon, lon, lon, lon + delta, lon - delta]
    url = (
        "https://api.open-meteo.com/v1/elevation"
        f"?latitude={','.join(str(x) for x in lats)}"
        f"&longitude={','.join(str(x) for x in lons)}"
    )
    data = fetch_json(url, timeout=20)
    elevs = data.get("elevation", [])
    if not elevs or elevs[0] is None:
        return None, None
    center_elev = float(elevs[0])
    if len(elevs) == 5 and all(v is not None for v in elevs):
        dz_ns = (float(elevs[1]) - float(elevs[2])) / (2 * 55.5)
        dx_ew = 2 * 55.5 * math.cos(math.radians(lat))
        dz_ew = (float(elevs[3]) - float(elevs[4])) / max(10.0, dx_ew)
        slope_rad = math.atan(math.sqrt(dz_ns ** 2 + dz_ew ** 2))
        slope_deg = round(math.degrees(slope_rad), 2)
    else:
        slope_deg = None
    return round(center_elev, 1), slope_deg


def compute_rolling(values, window):
    res = []
    for i in range(len(values)):
        start_i = max(0, i - window + 1)
        chunk = [float(v) for v in values[start_i:i + 1] if v is not None]
        res.append(round(sum(chunk), 2))
    return res


def build_historical_inventory():
    """Fetch real ERA5-Land rainfall & soil moisture around documented Maharashtra event dates."""
    records = []
    for loc in MAHARASHTRA_LOCATIONS:
        ev_date = loc.get("event_date")
        elev, slope_deg = fetch_elevation_and_slope(loc["lat"], loc["lon"])
        event_rain_1d = None
        event_rain_3d = None
        event_rain_7d = None
        event_soil_moisture = None

        if ev_date:
            try:
                dt = datetime.strptime(ev_date, "%Y-%m-%d")
                # Open-Meteo archive ends at current real date; skip future if ever outside range
                s_dt = (dt - timedelta(days=13)).strftime("%Y-%m-%d")
                e_dt = ev_date
                w = fetch_daily_weather_and_soil(loc["lat"], loc["lon"], s_dt, e_dt)
                p = [float(x or 0) for x in w["precip"]]
                if p:
                    event_rain_1d = round(p[-1], 2)
                    event_rain_3d = round(sum(p[-3:]), 2)
                    event_rain_7d = round(sum(p[-7:]), 2)
                sm_vals = [x for x in w["soil_moisture"][-3:] if x is not None]
                if sm_vals:
                    event_soil_moisture = round(sm_vals[-1], 4)
            except Exception as e:
                print(f"  Event weather note for {loc['station']} ({ev_date}): {e}")

        records.append({
            "region": "Maharashtra",
            "state": "Maharashtra",
            "district": loc["district"],
            "location_name": loc["station"],
            "latitude": loc["lat"],
            "longitude": loc["lon"],
            "event_date": ev_date,
            "data_type": loc["data_type"],
            "sensor_installed": False,
            "elevation_m": elev,
            "slope_deg": slope_deg,
            "event_rainfall_1d_mm": event_rain_1d,
            "event_rainfall_3d_mm": event_rain_3d,
            "event_rainfall_7d_mm": event_rain_7d,
            "event_soil_moisture_m3_m3": event_soil_moisture,
            "landslide_history": loc["landslide_history"],
            "impact_note": loc.get("impact_note"),
            "nrsc_atlas_2023_district_rank": loc.get("nrsc_rank_147"),
            "confidence": loc["confidence"],
            "data_source": loc["source"],
            "source_url": loc["source_url"],
            "weather_reanalysis_source": "Open-Meteo ERA5-Land Archive + Copernicus DEM (90m/30m)",
            "retrieved_at_utc": RETRIEVED_UTC,
        })
        time.sleep(0.25)

    inv_json = os.path.join(DATA_DIR, "maharashtra_landslide_inventory.json")
    inv_csv = os.path.join(DATA_DIR, "maharashtra_landslide_inventory.csv")
    payload = {
        "dataset_name": "Raksha 360 - Maharashtra Historical Landslide & Ghat Monitoring Inventory",
        "retrieved_at_utc": RETRIEVED_UTC,
        "total_locations": len(records),
        "historical_event_records": sum(1 for r in records if r["event_date"]),
        "districts_covered": sorted(list({r["district"] for r in records})),
        "sensor_disclaimer": "Locations are verified historical landslide sites and virtual/modelled monitoring points derived from GSI/NRSC/SDMA records and satellite/reanalysis weather. No physical ground sensors are claimed.",
        "records": records,
    }
    with open(inv_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    with open(inv_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)
    print(f"Saved Maharashtra inventory ({len(records)} locations) -> {inv_json}")
    return records


def build_pan_india_timeseries(mh_inventory):
    """Fetch unified 2025-2026 daily weather + soil moisture + DEM slope for MH + NER."""
    mh_lookup = {r["location_name"]: r for r in mh_inventory}
    all_stations = []
    for loc in MAHARASHTRA_LOCATIONS:
        inv = mh_lookup[loc["station"]]
        all_stations.append({
            **loc,
            "elevation_m": inv["elevation_m"],
            "slope_deg": inv["slope_deg"],
        })
    for stn in NER_STATIONS:
        elev, slope_deg = fetch_elevation_and_slope(stn["lat"], stn["lon"])
        all_stations.append({
            **stn,
            "elevation_m": elev,
            "slope_deg": slope_deg,
        })
        time.sleep(0.2)

    all_rows = []
    terrain_rows = []

    for stn in all_stations:
        print(f"Fetching {START_DATE}..{END_DATE} for [{stn['region']}] {stn['station']} ({stn['district']}, {stn['state']})")
        w = fetch_daily_weather_and_soil(stn["lat"], stn["lon"], START_DATE, END_DATE)
        times = w["time"]
        precip = w["precip"]
        r3d = compute_rolling(precip, 3)
        r7d = compute_rolling(precip, 7)
        r14d = compute_rolling(precip, 14)

        for i, date_str in enumerate(times):
            all_rows.append({
                "date": date_str,
                "region": stn["region"],
                "state": stn["state"],
                "district": stn["district"],
                "location_name": stn["station"],
                "latitude": stn["lat"],
                "longitude": stn["lon"],
                "elevation_m": stn["elevation_m"],
                "slope_deg": stn["slope_deg"],
                "rainfall_mm": precip[i],
                "rainfall_3d_mm": r3d[i],
                "rainfall_7d_mm": r7d[i],
                "rainfall_14d_mm": r14d[i],
                "soil_moisture_m3_m3": w["soil_moisture"][i],
                "temp_max_c": w["tmax"][i],
                "temp_min_c": w["tmin"][i],
                "wind_kmh": w["wind"][i],
                "data_type": stn["data_type"],
                "sensor_installed": False,
                "data_source": stn["source"],
                "confidence": stn["confidence"],
            })

        terrain_rows.append({
            "region": stn["region"],
            "state": stn["state"],
            "district": stn["district"],
            "location_name": stn["station"],
            "latitude": stn["lat"],
            "longitude": stn["lon"],
            "elevation_m": stn["elevation_m"],
            "slope_deg": stn["slope_deg"],
            "event_date": stn.get("event_date") or "",
            "landslide_history": stn["landslide_history"],
            "data_type": stn["data_type"],
            "sensor_installed": False,
            "confidence": stn["confidence"],
            "data_source": stn["source"],
            "last_updated": RETRIEVED_UTC,
        })
        time.sleep(0.25)

    ts_csv = os.path.join(DATA_DIR, "pan_india_rainfall_2025_2026.csv")
    ter_csv = os.path.join(DATA_DIR, "pan_india_terrain_stations.csv")
    with open(ts_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)
    with open(ter_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(terrain_rows[0].keys()))
        writer.writeheader()
        writer.writerows(terrain_rows)

    print(f"\nSaved {len(all_rows)} Pan-India daily rows -> {ts_csv}")
    print(f"Saved {len(terrain_rows)} Pan-India terrain stations -> {ter_csv}")


if __name__ == "__main__":
    print("=== Raksha 360 Pan-India Data Collector ===")
    fetch_gsi_maharashtra_reports()
    mh_inv = build_historical_inventory()
    build_pan_india_timeseries(mh_inv)
    print("DONE.")
