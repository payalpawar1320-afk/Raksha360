import json
import os

html_path = r'd:\SIH\index.html'
js_path   = r'd:\SIH\script.js'
data_path = r'd:\SIH\data\ner_data.js'
pred_path = r'd:\SIH\data\ner_predictions.js'
inv_path  = r'd:\SIH\data\maharashtra_landslide_inventory.json'
gsi_path  = r'd:\SIH\data\gsi_maharashtra_reports.json'

# 1. Check HTML IDs
with open(html_path, encoding='utf-8') as f:
    html = f.read()

required_ids = [
    'cardCritical', 'cardHigh', 'cardModerate', 'cardLow', 'cardRain',
    'alertBanner', 'alertMsg', 'stationTableBody',
    'regionFilterSelect', 'districtFilterSelect', 'locRegion', 'authRegionFilterSelect',
    'detailStation', 'detailState', 'detailScore', 'detailDate',
    'detailRainToday', 'detailRain7d', 'detailRain14d', 'detailElev', 'detailTemp',
    'gaugeFill', 'detailBadge', 'detailTrend',
    'factorRainBar', 'factor7dBar', 'factorElevBar', 'factorTempBar',
    'rainfallChart',
    'mlBox', 'mlModelName', 'mlClass', 'mlConf', 'mlScore', 'mlFactors', 'mlAccuracy',
    'dataBadge', 'warningGrid', 'authorityWarningGrid', 'layerHistory',
    'rainfallSlider', 'sliderVal', 'simScore', 'simAreas', 'simVillages',
]
missing = [rid for rid in required_ids if ('id="' + rid + '"') not in html]
print('HTML ID check:')
print('  Required IDs:', len(required_ids))
print('  Missing IDs:', missing if missing else 'NONE - all present')
assert not missing, f'Missing HTML IDs: {missing}'

# 2. Check JS functions
with open(js_path, encoding='utf-8') as f:
    js = f.read()
funcs = [
    'populateStatCards', 'populateStationTable', 'setDetailPanel',
    'buildRainfallChart', 'updateMLPanel', 'populateMLAccuracy',
    'updateAlertBanner', 'populateAlertsList', 'updateDataBadge',
    'populateWarningsInto', 'onRegionFilterChange', 'onDistrictFilterChange',
    'addHistoricalLandslideMarker', 'fitMapToRegion',
]
js_missing = [fn for fn in funcs if fn not in js]
print('JS functions:', 'ALL PRESENT' if not js_missing else ('MISSING: ' + str(js_missing)))
assert not js_missing, f'Missing JS functions: {js_missing}'

# 3. Parse ner_data.js (Pan-India: Maharashtra + NER)
with open(data_path, encoding='utf-8') as f:
    raw = f.read()
idx = raw.index('const NER_DATA = ') + len('const NER_DATA = ')
data = json.loads(raw[idx:raw.rindex(';')])
stations = data['stations']
mh_stations = [s for s in stations if s.get('region') == 'Maharashtra']
ner_stations = [s for s in stations if s.get('region') == 'NER']
mh_districts = sorted({s['district'] for s in mh_stations})
ner_states = sorted({s['state'] for s in ner_stations})

print('\n=== PAN-INDIA DATA CHECK ===')
print('Total stations:', len(stations), f'(Maharashtra={len(mh_stations)}, NER={len(ner_stations)})')
print('Maharashtra districts covered:', len(mh_districts), mh_districts)
print('NER states preserved:', len(ner_states), ner_states)
assert len(mh_stations) == 15, f'Expected 15 MH stations, got {len(mh_stations)}'
assert len(ner_stations) == 12, f'Expected 12 NER stations, got {len(ner_stations)}'
assert len(mh_districts) == 9, f'Expected 9 MH districts, got {len(mh_districts)}'
assert len(ner_states) == 8, f'Expected 8 NER states, got {len(ner_states)}'
for s in stations:
    assert s.get('sensor_installed') is False, f'Station {s["station"]} must explicitly mark sensor_installed=False'
    assert 15.0 <= s['lat'] <= 29.0 and 72.0 <= s['lon'] <= 97.0, f'Invalid coords for {s["station"]}'
    assert len(s['series_rain']) == 30, f'Expected 30-day series for {s["station"]}'

# 4. Parse ner_predictions.js
with open(pred_path, encoding='utf-8') as f:
    raw2 = f.read()
idx2 = raw2.index('const ML_PREDICTIONS = ') + len('const ML_PREDICTIONS = ')
ml = json.loads(raw2[idx2:raw2.rindex(';')])
print('\n=== ML_PREDICTIONS ===')
print('Model:', ml['model'], '| Overall Temporal Acc:', str(ml['accuracy_pct']) + '%')
print('Region Metrics:', ml.get('region_metrics'))
assert len(ml['predictions']) == 27, f'Expected 27 predictions, got {len(ml["predictions"])}'

# 5. Official inventory files check
with open(inv_path, encoding='utf-8') as f:
    inv = json.load(f)
with open(gsi_path, encoding='utf-8') as f:
    gsi = json.load(f)
print('\n=== OFFICIAL INVENTORY CHECK ===')
print('Maharashtra inventory records:', len(inv['records']), '| Historical events:', inv['historical_event_records'])
print('GSI official Maharashtra reports:', gsi['total_maharashtra_reports'])
assert inv['historical_event_records'] >= 14
assert gsi['total_maharashtra_reports'] >= 70

print('\nALL CHECKS PASSED - Pan-India (Maharashtra + NER) dashboard verified.')
