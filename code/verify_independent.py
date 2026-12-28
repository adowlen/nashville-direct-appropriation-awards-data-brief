#!/usr/bin/env python3
"""Independent verifier: stdlib csv only, separate code path."""
import collections, csv, json, pathlib, statistics
ROOT = pathlib.Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT / "data/direct_appropriation_raw.csv")))
for r in rows:
    r["Amount_f"] = float(r["Amount"]) if r["Amount"] not in ("", None) else None
    r["FY"] = int(float(r["Fiscal_Year_Ending"])) if r["Fiscal_Year_Ending"] else None
stats = json.loads((ROOT / "stats.json").read_text())
total = sum(r["Amount_f"] for r in rows if r["Amount_f"] is not None)
by_fy = collections.defaultdict(list)
for r in rows: by_fy[r["FY"]].append(r)
by_fy_out = [{"fiscal_year_ending": fy, "records": len(v), "dollars": float(sum(x["Amount_f"] for x in v)),
              "share_of_dollars_pct_derived": round(sum(x["Amount_f"] for x in v)/total*100, 2),
              "distinct_grantees_as_recorded": len(set(x["Grantee_Name"] for x in v))} for fy, v in sorted(by_fy.items())]
g = collections.defaultdict(list)
for r in rows: g[r["Grantee_Name"]].append(r)
gr = sorted(((name, len(v), float(sum(x["Amount_f"] for x in v)), len(set(x["FY"] for x in v)), min(x["FY"] for x in v), max(x["FY"] for x in v)) for name, v in g.items()), key=lambda x: (-x[2], x[0]))
top = [{"grantee_name_as_recorded": n, "records": c, "dollars": d, "share_of_dollars_pct_derived": round(d/total*100, 2), "distinct_fiscal_years": fy, "fy_min": mn, "fy_max": mx} for n, c, d, fy, mn, mx in gr[:20]]
out = {"total_records": len(rows), "total_amount_dollars": float(total), "fiscal_year_range": [min(r["FY"] for r in rows), max(r["FY"] for r in rows)],
       "by_fiscal_year": by_fy_out, "distinct_grantee_names_as_recorded": len(g),
       "grantees_with_single_record": sum(1 for v in g.values() if len(v)==1),
       "grantees_with_multiple_records": sum(1 for v in g.values() if len(v)>1),
       "repeat_grantee_dollars": float(sum(sum(x["Amount_f"] for x in v) for v in g.values() if len(v)>1)),
       "top_grantees": top, "max_records_per_grantee": max(len(v) for v in g.values()),
       "median_amount": float(statistics.median([r["Amount_f"] for r in rows if r["Amount_f"] is not None])),
       "amount_null": sum(1 for r in rows if r["Amount_f"] is None), "amount_zero": sum(1 for r in rows if r["Amount_f"]==0), "amount_negative": sum(1 for r in rows if r["Amount_f"] is not None and r["Amount_f"]<0)}
checks = {
 "total_records": out["total_records"] == stats["rows"], "total_amount": out["total_amount_dollars"] == stats["total_amount_dollars"],
 "fiscal_year_range": out["fiscal_year_range"] == stats["fiscal_year_range"], "by_fiscal_year": out["by_fiscal_year"] == stats["by_fiscal_year"],
 "distinct_grantees": out["distinct_grantee_names_as_recorded"] == stats["distinct_grantee_names_as_recorded"],
 "single": out["grantees_with_single_record"] == stats["grantees_with_single_record"],
 "multi": out["grantees_with_multiple_records"] == stats["grantees_with_multiple_records"],
 "repeat_dollars": out["repeat_grantee_dollars"] == stats["repeat_grantee_dollars"],
 "top_grantees": out["top_grantees"] == stats["top_grantees"], "max_records": out["max_records_per_grantee"] == stats["max_records_per_grantee"],
 "median": out["median_amount"] == stats["amount"]["median"],
 "null_zero_neg": [out["amount_null"], out["amount_zero"], out["amount_negative"]] == [stats["amount"]["null"], stats["amount"]["zero_rows"], stats["amount"]["negative_rows"]]}
out["checks_match_stats"] = checks; out["all_match"] = all(checks.values())
(ROOT / "data/verification_independent.json").write_text(json.dumps(out, indent=2))
print(json.dumps(checks, indent=2)); print("ALL MATCH:", out["all_match"])
assert out["all_match"]
