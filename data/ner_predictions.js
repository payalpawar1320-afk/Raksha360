// Raksha360 Pan-India (Maharashtra + NER) -- ML Predictions (auto-generated)
// Model: Gradient Boosting | Temporal Accuracy: 99.9% (MH: 100.0%, NER: 99.8%)
const ML_PREDICTIONS = {
  "model": "Gradient Boosting",
  "accuracy_pct": 99.9,
  "trained_on": 11637,
  "tested_on": 4995,
  "generated_at": "2026-09-08",
  "cutoff_date": "2026-03-08",
  "region_metrics": {
    "maharashtra_temporal_accuracy_pct": 100.0,
    "ner_temporal_accuracy_pct": 99.8,
    "cross_region_ner_to_mh_pct": 98.1,
    "cross_region_mh_to_ner_pct": 99.9
  },
  "feature_names": [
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
    "is_monsoon"
  ],
  "feature_importances": {
    "rainfall_7d": 93.7,
    "elevation_m": 5.4,
    "rainfall_1d": 0.6,
    "rainfall_3d": 0.2,
    "rainfall_14d": 0.0,
    "slope_deg": 0.0,
    "temp_range": 0.0,
    "soil_moisture": 0.0,
    "wind_kmh": 0.0,
    "temp_max": 0.0,
    "temp_min": 0.0,
    "month": 0.0,
    "is_monsoon": 0.0
  },
  "label_note": "Pan-India v2 model trained on 2025-2026 ERA5-Land daily rainfall, soil moisture, and DEM elevation/slope. Daily series labels are physics-informed threshold proxies; 14 Maharashtra locations also include verified historical disaster dates.",
  "predictions": [
    {
      "station": "Gaganbawda (Karul Ghat)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Kolhapur",
      "lat": 16.53,
      "lon": 73.81,
      "date": "2026-09-08",
      "predicted_class": "HIGH",
      "risk_score": 68,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 6.7,
        "rainfall_3d_mm": 37.6,
        "rainfall_7d_mm": 123.5,
        "rainfall_14d_mm": 227.9,
        "soil_moisture_m3_m3": 0.4985,
        "elevation_m": 245.0,
        "slope_deg": 24.86,
        "temp_max_c": 27.2,
        "temp_min_c": 23.3
      },
      "top_factors": [
        [
          "rainfall_7d",
          115.728
        ],
        [
          "elevation_m",
          13.133
        ],
        [
          "rainfall_14d",
          0.093
        ],
        [
          "rainfall_3d",
          0.078
        ]
      ]
    },
    {
      "station": "Ambeghar (Patan)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Satara",
      "lat": 17.277,
      "lon": 73.8404,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 41,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 9.2,
        "rainfall_3d_mm": 27.4,
        "rainfall_7d_mm": 82.0,
        "rainfall_14d_mm": 192.2,
        "soil_moisture_m3_m3": 0.4994,
        "elevation_m": 960.0,
        "slope_deg": 12.44,
        "temp_max_c": 23.2,
        "temp_min_c": 19.7
      },
      "top_factors": [
        [
          "rainfall_7d",
          76.839
        ],
        [
          "elevation_m",
          51.461
        ],
        [
          "rainfall_14d",
          0.078
        ],
        [
          "rainfall_1d",
          0.058
        ]
      ]
    },
    {
      "station": "Ambenali Ghat (Mahabaleshwar)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Satara",
      "lat": 17.93,
      "lon": 73.55,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 41,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 5.1,
        "rainfall_3d_mm": 22.9,
        "rainfall_7d_mm": 89.3,
        "rainfall_14d_mm": 219.4,
        "soil_moisture_m3_m3": 0.4966,
        "elevation_m": 377.0,
        "slope_deg": 26.45,
        "temp_max_c": 25.8,
        "temp_min_c": 22.6
      },
      "top_factors": [
        [
          "rainfall_7d",
          83.68
        ],
        [
          "elevation_m",
          20.209
        ],
        [
          "rainfall_14d",
          0.089
        ],
        [
          "rainfall_3d",
          0.047
        ]
      ]
    },
    {
      "station": "Amboli Ghat",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Sindhudurg",
      "lat": 15.9556,
      "lon": 73.9925,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 41,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 8.4,
        "rainfall_3d_mm": 25.3,
        "rainfall_7d_mm": 86.4,
        "rainfall_14d_mm": 197.8,
        "soil_moisture_m3_m3": 0.4969,
        "elevation_m": 643.0,
        "slope_deg": 29.66,
        "temp_max_c": 25.0,
        "temp_min_c": 21.0
      },
      "top_factors": [
        [
          "rainfall_7d",
          80.962
        ],
        [
          "elevation_m",
          34.468
        ],
        [
          "rainfall_14d",
          0.081
        ],
        [
          "rainfall_1d",
          0.053
        ]
      ]
    },
    {
      "station": "Bhor Ghat (Khandala)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Pune",
      "lat": 18.75,
      "lon": 73.38,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 41,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 10.8,
        "rainfall_3d_mm": 27.1,
        "rainfall_7d_mm": 74.0,
        "rainfall_14d_mm": 172.0,
        "soil_moisture_m3_m3": 0.5025,
        "elevation_m": 619.0,
        "slope_deg": 13.74,
        "temp_max_c": 25.3,
        "temp_min_c": 20.7
      },
      "top_factors": [
        [
          "rainfall_7d",
          69.343
        ],
        [
          "elevation_m",
          33.182
        ],
        [
          "rainfall_14d",
          0.07
        ],
        [
          "rainfall_1d",
          0.068
        ]
      ]
    },
    {
      "station": "Posare (Chiplun)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Ratnagiri",
      "lat": 17.4468,
      "lon": 73.4771,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 41,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 7.8,
        "rainfall_3d_mm": 28.2,
        "rainfall_7d_mm": 77.0,
        "rainfall_14d_mm": 142.6,
        "soil_moisture_m3_m3": 0.499,
        "elevation_m": 107.0,
        "slope_deg": 5.03,
        "temp_max_c": 27.9,
        "temp_min_c": 23.8
      },
      "top_factors": [
        [
          "rainfall_7d",
          72.154
        ],
        [
          "elevation_m",
          5.736
        ],
        [
          "rainfall_3d",
          0.058
        ],
        [
          "rainfall_14d",
          0.058
        ]
      ]
    },
    {
      "station": "Dasgaon (Mahad)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Raigad",
      "lat": 18.0915,
      "lon": 73.3648,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 40,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 8.7,
        "rainfall_3d_mm": 29.3,
        "rainfall_7d_mm": 66.1,
        "rainfall_14d_mm": 130.3,
        "soil_moisture_m3_m3": 0.4963,
        "elevation_m": 3.0,
        "slope_deg": 0.0,
        "temp_max_c": 29.0,
        "temp_min_c": 23.8
      },
      "top_factors": [
        [
          "rainfall_7d",
          61.94
        ],
        [
          "elevation_m",
          0.161
        ],
        [
          "rainfall_3d",
          0.06
        ],
        [
          "rainfall_1d",
          0.055
        ]
      ]
    },
    {
      "station": "Kasara Ghat (Igatpuri)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Nashik",
      "lat": 19.57,
      "lon": 73.48,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 40,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 4.7,
        "rainfall_3d_mm": 23.8,
        "rainfall_7d_mm": 70.2,
        "rainfall_14d_mm": 140.7,
        "soil_moisture_m3_m3": 0.4968,
        "elevation_m": 219.0,
        "slope_deg": 5.82,
        "temp_max_c": 27.9,
        "temp_min_c": 22.7
      },
      "top_factors": [
        [
          "rainfall_7d",
          65.782
        ],
        [
          "elevation_m",
          11.74
        ],
        [
          "rainfall_14d",
          0.057
        ],
        [
          "rainfall_3d",
          0.049
        ]
      ]
    },
    {
      "station": "Malshej Ghat",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Thane",
      "lat": 19.34,
      "lon": 73.77,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 39,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 7.9,
        "rainfall_3d_mm": 27.7,
        "rainfall_7d_mm": 97.4,
        "rainfall_14d_mm": 272.6,
        "soil_moisture_m3_m3": 0.4103,
        "elevation_m": 535.0,
        "slope_deg": 5.55,
        "temp_max_c": 25.2,
        "temp_min_c": 21.3
      },
      "top_factors": [
        [
          "rainfall_7d",
          91.27
        ],
        [
          "elevation_m",
          28.679
        ],
        [
          "rainfall_14d",
          0.111
        ],
        [
          "rainfall_3d",
          0.057
        ]
      ]
    },
    {
      "station": "Taliye (Mahad)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Raigad",
      "lat": 18.1097,
      "lon": 73.5839,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 39,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 8.1,
        "rainfall_3d_mm": 25.7,
        "rainfall_7d_mm": 100.1,
        "rainfall_14d_mm": 235.7,
        "soil_moisture_m3_m3": 0.4087,
        "elevation_m": 333.0,
        "slope_deg": 11.27,
        "temp_max_c": 26.2,
        "temp_min_c": 22.4
      },
      "top_factors": [
        [
          "rainfall_7d",
          93.8
        ],
        [
          "elevation_m",
          17.851
        ],
        [
          "rainfall_14d",
          0.096
        ],
        [
          "rainfall_3d",
          0.053
        ]
      ]
    },
    {
      "station": "Tamhini Ghat (Mulshi)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Pune",
      "lat": 18.4759,
      "lon": 73.4592,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 39,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 9.4,
        "rainfall_3d_mm": 23.2,
        "rainfall_7d_mm": 78.9,
        "rainfall_14d_mm": 195.8,
        "soil_moisture_m3_m3": 0.413,
        "elevation_m": 615.0,
        "slope_deg": 17.44,
        "temp_max_c": 24.4,
        "temp_min_c": 20.8
      },
      "top_factors": [
        [
          "rainfall_7d",
          73.934
        ],
        [
          "elevation_m",
          32.967
        ],
        [
          "rainfall_14d",
          0.08
        ],
        [
          "rainfall_1d",
          0.059
        ]
      ]
    },
    {
      "station": "Varandha Ghat (Bhor)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Pune",
      "lat": 18.1288,
      "lon": 73.6073,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 39,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 8.1,
        "rainfall_3d_mm": 25.7,
        "rainfall_7d_mm": 100.1,
        "rainfall_14d_mm": 235.7,
        "soil_moisture_m3_m3": 0.4087,
        "elevation_m": 506.0,
        "slope_deg": 34.01,
        "temp_max_c": 25.1,
        "temp_min_c": 21.4
      },
      "top_factors": [
        [
          "rainfall_7d",
          93.8
        ],
        [
          "elevation_m",
          27.124
        ],
        [
          "rainfall_14d",
          0.096
        ],
        [
          "rainfall_3d",
          0.053
        ]
      ]
    },
    {
      "station": "Malin (Ambegaon)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Pune",
      "lat": 19.1594,
      "lon": 73.6886,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 38,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 10.0,
        "rainfall_3d_mm": 29.6,
        "rainfall_7d_mm": 68.7,
        "rainfall_14d_mm": 158.0,
        "soil_moisture_m3_m3": 0.4091,
        "elevation_m": 776.0,
        "slope_deg": 15.74,
        "temp_max_c": 24.0,
        "temp_min_c": 20.2
      },
      "top_factors": [
        [
          "rainfall_7d",
          64.376
        ],
        [
          "elevation_m",
          41.598
        ],
        [
          "rainfall_14d",
          0.064
        ],
        [
          "rainfall_1d",
          0.063
        ]
      ]
    },
    {
      "station": "Irshalwadi (Khalapur)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Raigad",
      "lat": 18.9329,
      "lon": 73.2345,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 37,
      "confidence_pct": 100.0,
      "data_type": "historical_landslide_location",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 5.2,
        "rainfall_3d_mm": 17.6,
        "rainfall_7d_mm": 45.3,
        "rainfall_14d_mm": 103.0,
        "soil_moisture_m3_m3": 0.3966,
        "elevation_m": 442.0,
        "slope_deg": 21.67,
        "temp_max_c": 26.6,
        "temp_min_c": 21.1
      },
      "top_factors": [
        [
          "rainfall_7d",
          42.449
        ],
        [
          "elevation_m",
          23.694
        ],
        [
          "rainfall_14d",
          0.042
        ],
        [
          "rainfall_3d",
          0.036
        ]
      ]
    },
    {
      "station": "Jawhar (Sahyadri Foothills)",
      "region": "Maharashtra",
      "state": "Maharashtra",
      "district": "Palghar",
      "lat": 19.92,
      "lon": 73.23,
      "date": "2026-09-08",
      "predicted_class": "LOW",
      "risk_score": 15,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 2.6,
        "rainfall_3d_mm": 10.4,
        "rainfall_7d_mm": 33.0,
        "rainfall_14d_mm": 86.9,
        "soil_moisture_m3_m3": 0.4905,
        "elevation_m": 471.0,
        "slope_deg": 1.55,
        "temp_max_c": 26.0,
        "temp_min_c": 21.4
      },
      "top_factors": [
        [
          "rainfall_7d",
          30.923
        ],
        [
          "elevation_m",
          25.248
        ],
        [
          "rainfall_14d",
          0.035
        ],
        [
          "rainfall_3d",
          0.021
        ]
      ]
    },
    {
      "station": "Kohima",
      "region": "NER",
      "state": "Nagaland",
      "district": "Kohima",
      "lat": 25.67,
      "lon": 94.12,
      "date": "2026-09-08",
      "predicted_class": "CRITICAL",
      "risk_score": 96,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 17.5,
        "rainfall_3d_mm": 71.9,
        "rainfall_7d_mm": 246.8,
        "rainfall_14d_mm": 329.6,
        "soil_moisture_m3_m3": 0.5068,
        "elevation_m": 1458.0,
        "slope_deg": 15.68,
        "temp_max_c": 24.8,
        "temp_min_c": 18.9
      },
      "top_factors": [
        [
          "rainfall_7d",
          231.268
        ],
        [
          "elevation_m",
          78.157
        ],
        [
          "rainfall_3d",
          0.148
        ],
        [
          "rainfall_14d",
          0.134
        ]
      ]
    },
    {
      "station": "Aizawl",
      "region": "NER",
      "state": "Mizoram",
      "district": "Aizawl",
      "lat": 23.73,
      "lon": 92.72,
      "date": "2026-09-08",
      "predicted_class": "HIGH",
      "risk_score": 65,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 24.8,
        "rainfall_3d_mm": 49.6,
        "rainfall_7d_mm": 85.7,
        "rainfall_14d_mm": 189.1,
        "soil_moisture_m3_m3": 0.4162,
        "elevation_m": 973.0,
        "slope_deg": 24.81,
        "temp_max_c": 27.4,
        "temp_min_c": 19.7
      },
      "top_factors": [
        [
          "rainfall_7d",
          80.306
        ],
        [
          "elevation_m",
          52.158
        ],
        [
          "rainfall_1d",
          0.155
        ],
        [
          "rainfall_3d",
          0.102
        ]
      ]
    },
    {
      "station": "Silchar",
      "region": "NER",
      "state": "Assam",
      "district": "Cachar",
      "lat": 24.81,
      "lon": 92.79,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 42,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 12.4,
        "rainfall_3d_mm": 44.9,
        "rainfall_7d_mm": 111.1,
        "rainfall_14d_mm": 291.7,
        "soil_moisture_m3_m3": 0.4982,
        "elevation_m": 22.0,
        "slope_deg": 0.52,
        "temp_max_c": 32.2,
        "temp_min_c": 25.0
      },
      "top_factors": [
        [
          "rainfall_7d",
          104.108
        ],
        [
          "elevation_m",
          1.179
        ],
        [
          "rainfall_14d",
          0.119
        ],
        [
          "rainfall_3d",
          0.093
        ]
      ]
    },
    {
      "station": "Agartala",
      "region": "NER",
      "state": "Tripura",
      "district": "West Tripura",
      "lat": 23.83,
      "lon": 91.28,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 40,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 5.6,
        "rainfall_3d_mm": 56.9,
        "rainfall_7d_mm": 88.5,
        "rainfall_14d_mm": 156.0,
        "soil_moisture_m3_m3": 0.4672,
        "elevation_m": 12.0,
        "slope_deg": 1.65,
        "temp_max_c": 32.4,
        "temp_min_c": 25.2
      },
      "top_factors": [
        [
          "rainfall_7d",
          82.93
        ],
        [
          "elevation_m",
          0.643
        ],
        [
          "rainfall_3d",
          0.117
        ],
        [
          "rainfall_14d",
          0.064
        ]
      ]
    },
    {
      "station": "Cherrapunji",
      "region": "NER",
      "state": "Meghalaya",
      "district": "East Khasi Hills",
      "lat": 25.27,
      "lon": 91.73,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 40,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 4.7,
        "rainfall_3d_mm": 11.5,
        "rainfall_7d_mm": 65.1,
        "rainfall_14d_mm": 130.4,
        "soil_moisture_m3_m3": 0.4789,
        "elevation_m": 1304.0,
        "slope_deg": 2.14,
        "temp_max_c": 24.3,
        "temp_min_c": 18.5
      },
      "top_factors": [
        [
          "elevation_m",
          69.902
        ],
        [
          "rainfall_7d",
          61.003
        ],
        [
          "rainfall_14d",
          0.053
        ],
        [
          "rainfall_1d",
          0.029
        ]
      ]
    },
    {
      "station": "Dibrugarh",
      "region": "NER",
      "state": "Assam",
      "district": "Dibrugarh",
      "lat": 27.48,
      "lon": 94.91,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 40,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 9.4,
        "rainfall_3d_mm": 32.0,
        "rainfall_7d_mm": 76.1,
        "rainfall_14d_mm": 173.0,
        "soil_moisture_m3_m3": 0.4938,
        "elevation_m": 107.0,
        "slope_deg": 0.58,
        "temp_max_c": 32.3,
        "temp_min_c": 25.3
      },
      "top_factors": [
        [
          "rainfall_7d",
          71.311
        ],
        [
          "elevation_m",
          5.736
        ],
        [
          "rainfall_14d",
          0.071
        ],
        [
          "rainfall_3d",
          0.066
        ]
      ]
    },
    {
      "station": "Pasighat",
      "region": "NER",
      "state": "Arunachal Pradesh",
      "district": "East Siang",
      "lat": 28.06,
      "lon": 95.33,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 40,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 4.4,
        "rainfall_3d_mm": 29.2,
        "rainfall_7d_mm": 68.7,
        "rainfall_14d_mm": 147.1,
        "soil_moisture_m3_m3": 0.4859,
        "elevation_m": 163.0,
        "slope_deg": 0.78,
        "temp_max_c": 32.2,
        "temp_min_c": 25.1
      },
      "top_factors": [
        [
          "rainfall_7d",
          64.376
        ],
        [
          "elevation_m",
          8.738
        ],
        [
          "rainfall_3d",
          0.06
        ],
        [
          "rainfall_14d",
          0.06
        ]
      ]
    },
    {
      "station": "Guwahati",
      "region": "NER",
      "state": "Assam",
      "district": "Kamrup",
      "lat": 26.1,
      "lon": 91.77,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 39,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 4.8,
        "rainfall_3d_mm": 20.7,
        "rainfall_7d_mm": 54.6,
        "rainfall_14d_mm": 142.7,
        "soil_moisture_m3_m3": 0.4651,
        "elevation_m": 161.0,
        "slope_deg": 15.7,
        "temp_max_c": 32.6,
        "temp_min_c": 25.6
      },
      "top_factors": [
        [
          "rainfall_7d",
          51.164
        ],
        [
          "elevation_m",
          8.63
        ],
        [
          "rainfall_14d",
          0.058
        ],
        [
          "rainfall_3d",
          0.043
        ]
      ]
    },
    {
      "station": "Gangtok",
      "region": "NER",
      "state": "Sikkim",
      "district": "East Sikkim",
      "lat": 27.33,
      "lon": 88.62,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 38,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 5.3,
        "rainfall_3d_mm": 29.8,
        "rainfall_7d_mm": 76.9,
        "rainfall_14d_mm": 169.5,
        "soil_moisture_m3_m3": 0.4062,
        "elevation_m": 1588.0,
        "slope_deg": 14.36,
        "temp_max_c": 24.8,
        "temp_min_c": 17.8
      },
      "top_factors": [
        [
          "elevation_m",
          85.126
        ],
        [
          "rainfall_7d",
          72.06
        ],
        [
          "rainfall_14d",
          0.069
        ],
        [
          "rainfall_3d",
          0.061
        ]
      ]
    },
    {
      "station": "Imphal",
      "region": "NER",
      "state": "Manipur",
      "district": "Imphal West",
      "lat": 24.82,
      "lon": 93.94,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 38,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 9.7,
        "rainfall_3d_mm": 13.0,
        "rainfall_7d_mm": 47.4,
        "rainfall_14d_mm": 152.7,
        "soil_moisture_m3_m3": 0.4412,
        "elevation_m": 782.0,
        "slope_deg": 0.77,
        "temp_max_c": 27.6,
        "temp_min_c": 22.5
      },
      "top_factors": [
        [
          "rainfall_7d",
          44.417
        ],
        [
          "elevation_m",
          41.919
        ],
        [
          "rainfall_14d",
          0.062
        ],
        [
          "rainfall_1d",
          0.061
        ]
      ]
    },
    {
      "station": "Itanagar",
      "region": "NER",
      "state": "Arunachal Pradesh",
      "district": "Papum Pare",
      "lat": 27.08,
      "lon": 93.61,
      "date": "2026-09-08",
      "predicted_class": "MODERATE",
      "risk_score": 37,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 3.9,
        "rainfall_3d_mm": 14.2,
        "rainfall_7d_mm": 56.2,
        "rainfall_14d_mm": 116.6,
        "soil_moisture_m3_m3": 0.3844,
        "elevation_m": 220.0,
        "slope_deg": 12.91,
        "temp_max_c": 30.7,
        "temp_min_c": 24.5
      },
      "top_factors": [
        [
          "rainfall_7d",
          52.663
        ],
        [
          "elevation_m",
          11.793
        ],
        [
          "rainfall_14d",
          0.048
        ],
        [
          "rainfall_3d",
          0.029
        ]
      ]
    },
    {
      "station": "Shillong",
      "region": "NER",
      "state": "Meghalaya",
      "district": "East Khasi Hills",
      "lat": 25.57,
      "lon": 91.88,
      "date": "2026-09-08",
      "predicted_class": "LOW",
      "risk_score": 14,
      "confidence_pct": 100.0,
      "data_type": "virtual_monitoring_point",
      "sensor_installed": false,
      "feature_values": {
        "rainfall_today_mm": 6.9,
        "rainfall_3d_mm": 13.6,
        "rainfall_7d_mm": 33.7,
        "rainfall_14d_mm": 89.6,
        "soil_moisture_m3_m3": 0.4797,
        "elevation_m": 1513.0,
        "slope_deg": 1.18,
        "temp_max_c": 25.4,
        "temp_min_c": 18.0
      },
      "top_factors": [
        [
          "elevation_m",
          81.105
        ],
        [
          "rainfall_7d",
          31.579
        ],
        [
          "rainfall_1d",
          0.043
        ],
        [
          "rainfall_14d",
          0.037
        ]
      ]
    }
  ]
};
