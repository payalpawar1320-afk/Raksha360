"""
Raksha 360 -- Pan-India (Maharashtra + NER) ML Pipeline (v2)
Preserves original train_model.py (NER baseline) untouched.

Reads:
  - pan_india_rainfall_2025_2026.csv (15 Maharashtra + 12 NER stations, Jan 2025 - Sep 2026)
  - pan_india_terrain_stations.csv
  - maharashtra_landslide_inventory.json

Outputs:
  - data/pan_india_model_report.json (detailed NER vs Maharashtra validation comparison)
  - data/ner_predictions.json & data/ner_predictions.js (const ML_PREDICTIONS, compatible with dashboard)
  - data/ner_data.js (const NER_DATA, 15 Maharashtra prioritized + 12 preserved NER stations)
"""

import csv
import json
import os
from collections import defaultdict

import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import classification_report
from sklearn.preprocessing import LabelEncoder

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(DATA_DIR, "pan_india_rainfall_2025_2026.csv")
TERRAIN_FILE = os.path.join(DATA_DIR, "pan_india_terrain_stations.csv")
INV_FILE = os.path.join(DATA_DIR, "maharashtra_landslide_inventory.json")

OUT_PRED_JSON = os.path.join(DATA_DIR, "ner_predictions.json")
OUT_PRED_JS = os.path.join(DATA_DIR, "ner_predictions.js")
OUT_DATA_JS = os.path.join(DATA_DIR, "ner_data.js")
OUT_REPORT = os.path.join(DATA_DIR, "pan_india_model_report.json")


def derive_risk_class_pan_india(rain_1d, rain_3d, rain_7d, soil_m, elev, slope_deg, region):
    """
    Physics-informed threshold proxy for both Himalayan/NER & Western Ghats/Konkan terrains.
    Unlike the NER-only v1 rule (which required elev > 800m), this incorporates local DEM slope,
    soil saturation (m3/m3), and 1d/3d/7d rainfall so low-elevation steep Konkan/Sahyadri
    escarpments (100-500m) are not blind-spotted.
    Documented limitation: 2025-2026 daily series uses threshold proxies rather than daily event logs.
    """
    steep_or_high = (slope_deg >= 10.0) or (elev >= 500.0)
    saturated = soil_m >= 0.40

    if (rain_7d >= 220 and (steep_or_high or saturated)) or (rain_1d >= 110 and slope_deg >= 8.0) or (rain_3d >= 200 and saturated):
        return "CRITICAL"
    if (rain_7d >= 120 and (steep_or_high or saturated)) or rain_1d >= 65 or (rain_7d >= 85 and elev >= 700):
        return "HIGH"
    if rain_7d >= 40 or rain_1d >= 22 or (rain_3d >= 35 and soil_m >= 0.38):
        return "MODERATE"
    return "LOW"


def load_dataset():
    with open(CSV_FILE, "r", encoding="utf-8") as f:
        raw = list(csv.DictReader(f))
    with open(TERRAIN_FILE, "r", encoding="utf-8") as f:
        terrain_rows = {r["location_name"]: r for r in csv.DictReader(f)}
    with open(INV_FILE, "r", encoding="utf-8") as f:
        inv_data = json.load(f)
    inv_lookup = {r["location_name"]: r for r in inv_data.get("records", [])}
    return raw, terrain_rows, inv_lookup


FEATURE_NAMES = [
    "rainfall_1d",
    "rainfall_3d",
    "rainfall_7d",
    "rainfall_14d",
    "soil_moisture",
    "elevation_m",
    "slope_deg",
    "temp_max",
    "temp_min",
    "temp_range",
    "wind_kmh",
    "month",
    "is_monsoon",
]


def main():
    raw, terrain_rows, inv_lookup = load_dataset()
    print(f"Loaded {len(raw)} Pan-India daily records across {len(terrain_rows)} stations.")

    # Sort chronologically first to guarantee temporal ordering without leakage
    raw.sort(key=lambda r: (r["date"], r["region"], r["location_name"]))

    rows_features = []
    rows_labels = []
    rows_meta = []
    by_station = defaultdict(list)

    for r in raw:
        rain1d = float(r["rainfall_mm"] or 0)
        rain3d = float(r["rainfall_3d_mm"] or 0)
        rain7d = float(r["rainfall_7d_mm"] or 0)
        rain14d = float(r["rainfall_14d_mm"] or 0)
        soil_m = float(r["soil_moisture_m3_m3"] or 0.25)
        elev = float(r["elevation_m"] or 0)
        slope = float(r["slope_deg"] or 0)
        tmax = float(r["temp_max_c"] or 25)
        tmin = float(r["temp_min_c"] or 15)
        wind = float(r["wind_kmh"] or 0)
        month = int(r["date"][5:7])
        is_mon = 1 if 6 <= month <= 9 else 0
        t_range = round(tmax - tmin, 2)

        feats = [
            rain1d, rain3d, rain7d, rain14d,
            soil_m, elev, slope,
            tmax, tmin, t_range, wind,
            float(month), float(is_mon),
        ]
        label = derive_risk_class_pan_india(rain1d, rain3d, rain7d, soil_m, elev, slope, r["region"])

        rows_features.append(feats)
        rows_labels.append(label)
        meta = {
            "date": r["date"],
            "region": r["region"],
            "state": r["state"],
            "district": r["district"],
            "station": r["location_name"],
            "lat": float(r["latitude"]),
            "lon": float(r["longitude"]),
            "data_type": r["data_type"],
            "data_source": r["data_source"],
            "confidence": r["confidence"],
        }
        rows_meta.append(meta)
        by_station[r["location_name"]].append({
            "date": r["date"],
            "rain1d": rain1d,
            "rain3d": rain3d,
            "rain7d": rain7d,
            "rain14d": rain14d,
            "soil_moisture": soil_m,
            "elev": elev,
            "slope": slope,
            "tmax": tmax,
            "tmin": tmin,
            "feats": feats,
            "label": label,
            "meta": meta,
        })

    X = np.array(rows_features, dtype=float)
    le = LabelEncoder()
    y = le.fit_transform(rows_labels)

    # Temporal split by date (70% earliest dates -> train, 30% latest dates -> test)
    unique_dates = sorted({m["date"] for m in rows_meta})
    cutoff_date = unique_dates[int(len(unique_dates) * 0.70)]
    train_mask = np.array([m["date"] < cutoff_date for m in rows_meta])
    test_mask = ~train_mask
    mh_mask = np.array([m["region"] == "Maharashtra" for m in rows_meta])
    ner_mask = np.array([m["region"] == "NER" for m in rows_meta])

    X_train, y_train = X[train_mask], y[train_mask]
    X_test, y_test = X[test_mask], y[test_mask]

    rf = RandomForestClassifier(
        n_estimators=200, max_depth=12, min_samples_leaf=4,
        random_state=42, n_jobs=-1, class_weight="balanced",
    )
    gb = GradientBoostingClassifier(
        n_estimators=150, max_depth=5, learning_rate=0.1, random_state=42
    )

    rf.fit(X_train, y_train)
    gb.fit(X_train, y_train)

    rf_acc = round(100.0 * float((rf.predict(X_test) == y_test).mean()), 1)
    gb_acc = round(100.0 * float((gb.predict(X_test) == y_test).mean()), 1)

    best_model = gb if gb_acc >= rf_acc else rf
    best_name = "Gradient Boosting" if gb_acc >= rf_acc else "Random Forest"
    best_acc = max(rf_acc, gb_acc)

    # Regional temporal evaluation (no leakage)
    mh_test_mask = test_mask & mh_mask
    ner_test_mask = test_mask & ner_mask
    mh_temporal_acc = round(100.0 * float((best_model.predict(X[mh_test_mask]) == y[mh_test_mask]).mean()), 1)
    ner_temporal_acc = round(100.0 * float((best_model.predict(X[ner_test_mask]) == y[ner_test_mask]).mean()), 1)

    # Cross-region transfer check (train strictly on NER -> test on MH, and vice versa)
    gb_ner_only = GradientBoostingClassifier(n_estimators=120, max_depth=5, learning_rate=0.1, random_state=42)
    gb_ner_only.fit(X[ner_mask], y[ner_mask])
    ner_to_mh_acc = round(100.0 * float((gb_ner_only.predict(X[mh_mask]) == y[mh_mask]).mean()), 1)

    gb_mh_only = GradientBoostingClassifier(n_estimators=120, max_depth=5, learning_rate=0.1, random_state=42)
    gb_mh_only.fit(X[mh_mask], y[mh_mask])
    mh_to_ner_acc = round(100.0 * float((gb_mh_only.predict(X[ner_mask]) == y[ner_mask]).mean()), 1)

    print(f"Best Pan-India model: {best_name} | Overall temporal acc: {best_acc}% (cutoff={cutoff_date})")
    print(f"  Maharashtra temporal acc: {mh_temporal_acc}% | NER temporal acc: {ner_temporal_acc}%")
    print(f"  Cross-region transfer: Train NER->Test MH = {ner_to_mh_acc}% | Train MH->Test NER = {mh_to_ner_acc}%")

    importances = best_model.feature_importances_
    feat_ranked = sorted(zip(FEATURE_NAMES, importances), key=lambda x: -x[1])

    # Generate predictions & dashboard station records for latest snapshot date (2026-09-08)
    predictions = []
    dashboard_stations = []

    for stn_name, records in by_station.items():
        records.sort(key=lambda x: x["date"])
        latest = records[-1]
        last30 = records[-30:]
        ter = terrain_rows[stn_name]
        inv = inv_lookup.get(stn_name, {})

        feat_arr = np.array([latest["feats"]])
        pred_idx = int(best_model.predict(feat_arr)[0])
        pred_proba = best_model.predict_proba(feat_arr)[0]
        pred_label = le.classes_[pred_idx]
        conf_pct = round(float(pred_proba[pred_idx]) * 100, 1)

        # Continuous risk score (0-100) combining class probabilities + antecedent rain + soil saturation
        prob_score = 0.0
        for i, cls in enumerate(le.classes_):
            w = {"CRITICAL": 95, "HIGH": 68, "MODERATE": 38, "LOW": 10}.get(cls, 15)
            prob_score += float(pred_proba[i]) * w
        # Subtle hydrological tie-breaker within band so stations rank meaningfully
        hydro_bonus = min(10.0, latest["rain7d"] / 35.0) + min(5.0, max(0.0, (latest["soil_moisture"] - 0.30) * 25.0))
        risk_score = int(max(4, min(99, round(prob_score * 0.88 + hydro_bonus))))

        # Match risk_level label cleanly with score/predicted class
        if risk_score >= 75 or pred_label == "CRITICAL":
            risk_level = "CRITICAL"
        elif risk_score >= 55 or pred_label == "HIGH":
            risk_level = "HIGH"
        elif risk_score >= 25 or pred_label == "MODERATE":
            risk_level = "MODERATE"
        else:
            risk_level = "LOW"

        feat_contribs = {
            fname: round(float(fval) * float(fimp), 3)
            for fname, fval, fimp in zip(FEATURE_NAMES, latest["feats"], importances)
        }

        predictions.append({
            "station": stn_name,
            "region": latest["meta"]["region"],
            "state": latest["meta"]["state"],
            "district": latest["meta"]["district"],
            "lat": latest["meta"]["lat"],
            "lon": latest["meta"]["lon"],
            "date": latest["date"],
            "predicted_class": pred_label,
            "risk_score": risk_score,
            "confidence_pct": conf_pct,
            "data_type": latest["meta"]["data_type"],
            "sensor_installed": False,
            "feature_values": {
                "rainfall_today_mm": round(latest["rain1d"], 1),
                "rainfall_3d_mm": round(latest["rain3d"], 1),
                "rainfall_7d_mm": round(latest["rain7d"], 1),
                "rainfall_14d_mm": round(latest["rain14d"], 1),
                "soil_moisture_m3_m3": round(latest["soil_moisture"], 4),
                "elevation_m": round(latest["elev"], 0),
                "slope_deg": round(latest["slope"], 2),
                "temp_max_c": round(latest["tmax"], 1),
                "temp_min_c": round(latest["tmin"], 1),
            },
            "top_factors": sorted(feat_contribs.items(), key=lambda x: -x[1])[:4],
        })

        dashboard_stations.append({
            "station": stn_name,
            "region": latest["meta"]["region"],
            "state": latest["meta"]["state"],
            "district": latest["meta"]["district"],
            "lat": latest["meta"]["lat"],
            "lon": latest["meta"]["lon"],
            "elevation_m": round(latest["elev"], 1),
            "slope_deg": round(latest["slope"], 2),
            "soil_moisture": round(latest["soil_moisture"], 4),
            "date": latest["date"],
            "rainfall_today": round(latest["rain1d"], 1),
            "rainfall_7d": round(latest["rain7d"], 1),
            "rainfall_14d": round(latest["rain14d"], 1),
            "temp_max": round(latest["tmax"], 1),
            "temp_min": round(latest["tmin"], 1),
            "risk_score": risk_score,
            "risk_level": risk_level,
            "event_date": ter.get("event_date") or None,
            "landslide_history": ter.get("landslide_history") or "",
            "impact_note": inv.get("impact_note") or "",
            "nrsc_rank": inv.get("nrsc_atlas_2023_district_rank"),
            "data_type": ter.get("data_type") or "virtual_monitoring_point",
            "sensor_installed": False,
            "data_source": ter.get("data_source") or "Open-Meteo Archive",
            "confidence": ter.get("confidence") or "medium",
            "last_updated": ter.get("last_updated") or latest["date"],
            "series_dates": [x["date"] for x in last30],
            "series_rain": [round(x["rain1d"], 1) for x in last30],
            "series_r7d": [round(x["rain7d"], 1) for x in last30],
        })

    # Prioritize Maharashtra first (sorted by risk_score desc within region), then NER (sorted by risk_score desc)
    dashboard_stations.sort(key=lambda s: (0 if s["region"] == "Maharashtra" else 1, -s["risk_score"], s["station"]))
    predictions.sort(key=lambda p: (0 if p["region"] == "Maharashtra" else 1, -p["risk_score"], p["station"]))

    # Stat cards (overall across Pan-India)
    stat_cards = {
        "critical": sum(1 for s in dashboard_stations if s["risk_level"] == "CRITICAL"),
        "high": sum(1 for s in dashboard_stations if s["risk_level"] == "HIGH"),
        "moderate": sum(1 for s in dashboard_stations if s["risk_level"] == "MODERATE"),
        "low": sum(1 for s in dashboard_stations if s["risk_level"] == "LOW"),
        "avg_rain_today": round(sum(s["rainfall_today"] for s in dashboard_stations) / max(1, len(dashboard_stations)), 1),
    }

    pred_output = {
        "model": best_name,
        "accuracy_pct": best_acc,
        "trained_on": int(train_mask.sum()),
        "tested_on": int(test_mask.sum()),
        "generated_at": END_DATE_STR if False else unique_dates[-1],
        "cutoff_date": cutoff_date,
        "region_metrics": {
            "maharashtra_temporal_accuracy_pct": mh_temporal_acc,
            "ner_temporal_accuracy_pct": ner_temporal_acc,
            "cross_region_ner_to_mh_pct": ner_to_mh_acc,
            "cross_region_mh_to_ner_pct": mh_to_ner_acc,
        },
        "feature_names": FEATURE_NAMES,
        "feature_importances": {n: round(float(v) * 100, 1) for n, v in feat_ranked},
        "label_note": (
            "Pan-India v2 model trained on 2025-2026 ERA5-Land daily rainfall, soil moisture, and DEM elevation/slope. "
            "Daily series labels are physics-informed threshold proxies; 14 Maharashtra locations also include verified historical disaster dates."
        ),
        "predictions": predictions,
    }

    with open(OUT_PRED_JSON, "w", encoding="utf-8") as f:
        json.dump(pred_output, f, indent=2)
    with open(OUT_PRED_JS, "w", encoding="utf-8") as f:
        f.write(
            f"// Raksha360 Pan-India (Maharashtra + NER) -- ML Predictions (auto-generated)\n"
            f"// Model: {best_name} | Temporal Accuracy: {best_acc}% (MH: {mh_temporal_acc}%, NER: {ner_temporal_acc}%)\n"
            f"const ML_PREDICTIONS = {json.dumps(pred_output, indent=2)};\n"
        )

    ner_data_payload = {
        "generated_at": unique_dates[-1],
        "source": "Open-Meteo ERA5-Land Archive + DEM (2025-2026) · GSI & NRSC Landslide Atlas",
        "regions": ["Maharashtra", "NER"],
        "stat_cards": stat_cards,
        "stations": dashboard_stations,
    }
    with open(OUT_DATA_JS, "w", encoding="utf-8") as f:
        f.write(
            "// Raksha360 Pan-India (Maharashtra + NER) — Real Reanalysis & Historical Inventory Data\n"
            "// Sources: Open-Meteo ERA5-Land Archive (2025-2026), Copernicus DEM, GSI Bhusanket, NRSC Landslide Atlas (2023)\n"
            f"const NER_DATA = {json.dumps(ner_data_payload, indent=2)};\n"
        )

    report = {
        "model": best_name,
        "rf_temporal_accuracy_pct": rf_acc,
        "gb_temporal_accuracy_pct": gb_acc,
        "overall_temporal_accuracy_pct": best_acc,
        "temporal_cutoff_date": cutoff_date,
        "train_rows": int(train_mask.sum()),
        "test_rows": int(test_mask.sum()),
        "maharashtra_temporal_accuracy_pct": mh_temporal_acc,
        "ner_temporal_accuracy_pct": ner_temporal_acc,
        "cross_region_ner_to_mh_pct": ner_to_mh_acc,
        "cross_region_mh_to_ner_pct": mh_to_ner_acc,
        "class_distribution": {cls: rows_labels.count(cls) for cls in sorted(set(rows_labels))},
        "feature_importances_pct": {n: round(float(v) * 100, 1) for n, v in feat_ranked},
        "station_snapshot_summary": [
            {
                "region": s["region"],
                "district": s["district"],
                "station": s["station"],
                "risk_score": s["risk_score"],
                "risk_level": s["risk_level"],
                "rain_1d": s["rainfall_today"],
                "rain_7d": s["rainfall_7d"],
                "soil_moisture": s["soil_moisture"],
                "slope_deg": s["slope_deg"],
            }
            for s in dashboard_stations
        ],
    }
    with open(OUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("\nSaved:", OUT_PRED_JSON)
    print("Saved:", OUT_PRED_JS)
    print("Saved:", OUT_DATA_JS)
    print("Saved:", OUT_REPORT)
    print("\nSnapshot summary:")
    for s in dashboard_stations:
        print(f"  [{s['region'][:2]}] {s['station'].ljust(30)} {s['district'].ljust(16)} {s['risk_level'].ljust(9)} score={str(s['risk_score']).rjust(2)} rain7d={s['rainfall_7d']}mm")


if __name__ == "__main__":
    main()
