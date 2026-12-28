#!/usr/bin/env python3
"""Pull all Direct_Appropriation_Awards_view records (table 0)."""
import csv, json, pathlib
import requests

BASE = "https://services2.arcgis.com/HdTo6HJqh92wn4D8/ArcGIS/rest/services/Direct_Appropriation_Awards_view/FeatureServer/0"
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

def main():
    s = requests.Session()
    meta = s.get(BASE, params={"f": "json"}, timeout=60).json()
    count = s.get(BASE + "/query", params={"where": "1=1", "returnCountOnly": "true", "f": "json"}, timeout=60).json()["count"]
    features, offset = [], 0
    while True:
        r = s.get(BASE + "/query", params={"where": "1=1", "outFields": "*", "f": "json",
                    "resultOffset": offset, "resultRecordCount": 2000, "orderByFields": "OBJECTID"}, timeout=120)
        r.raise_for_status()
        j = r.json()
        batch = j.get("features", [])
        features.extend(batch)
        if len(batch) < 2000 or len(features) >= count:
            break
        offset += len(batch)
    (DATA / "direct_appropriation_raw.json").write_text(json.dumps({"features": features}, indent=2))
    fields = [f["name"] for f in meta["fields"]]
    rows = [dict(ft["attributes"]) for ft in features]
    with open(DATA / "direct_appropriation_raw.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    log = {"source_dataset": "Direct_Appropriation_Awards_view (Metropolitan Government of Nashville and Davidson County, ArcGIS FeatureServer table 0)",
           "service_url": BASE, "query_url": BASE + "/query?where=1=1&outFields=*&f=json",
           "pull_date": "2026-12-28", "server_count": count, "pulled_records": len(features), "fields": fields}
    (DATA / "pull_log.json").write_text(json.dumps(log, indent=2))
    print(json.dumps(log, indent=2))
    assert len(features) == count, f"{len(features)} != {count}"

if __name__ == "__main__":
    main()
