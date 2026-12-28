#!/usr/bin/env python3
"""Build stats.json from raw CSV. All shares derived here."""
import collections, json, pathlib, re, statistics
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Transparent keyword rules for Description_of_Service grouping (lowercase substring match, first matching rule in order wins; remainder is Other).
RULES = [
    ("Youth, children and education", ["youth", "child", "student", "school", "education", "tutor", "mentor", "college", "literacy", "reading", "stem", "after school", "afterschool"]),
    ("Arts, culture and history", ["art", "music", "theatre", "theater", "cultural", "culture", "history", "historic", "museum", "dance", "film"]),
    ("Health and human services", ["health", "medical", "mental", "clinic", "food", "hunger", "homeless", "housing", "shelter", "domestic", "senior", "disabilit", "recovery", "substance", "wellness", "family", "families", "victim"]),
    ("Public safety and justice", ["safety", "police", "fire", "justice", "legal", "court", "violence", "emergency"]),
    ("Community, neighborhood and economic development", ["community", "neighborhood", "economic", "workforce", "job", "business", "entrepreneur", "development", "park", "environment", "animal", "veteran", "immigrant", "refugee", "transportation", "transit", "commuter"]),
]

def classify(desc):
    t = (desc or "").lower()
    for label, kws in RULES:
        if any(k in t for k in kws):
            return label
    return "Other / not matched by keyword rules"

def main():
    df = pd.read_csv(DATA / "direct_appropriation_raw.csv")
    total_records = len(df)
    total_amount = float(df["Amount"].dropna().sum())
    assert total_records == 268
    fy = df.groupby("Fiscal_Year_Ending").agg(records=("Amount", "size"), dollars=("Amount", "sum"), distinct_grantees=("Grantee_Name", "nunique")).reset_index()
    by_fy = [{"fiscal_year_ending": int(r.Fiscal_Year_Ending), "records": int(r.records), "dollars": float(r.dollars),
              "share_of_dollars_pct_derived": round(float(r.dollars)/total_amount*100, 2),
              "distinct_grantees_as_recorded": int(r.distinct_grantees)} for r in fy.sort_values("Fiscal_Year_Ending").itertuples()]
    g = df.groupby("Grantee_Name").agg(records=("Amount", "size"), dollars=("Amount", "sum"), fiscal_years=("Fiscal_Year_Ending", "nunique"),
                                       fy_min=("Fiscal_Year_Ending", "min"), fy_max=("Fiscal_Year_Ending", "max")).reset_index().sort_values(["dollars", "Grantee_Name"], ascending=[False, True])
    top_grantees = [{"grantee_name_as_recorded": r.Grantee_Name, "records": int(r.records), "dollars": float(r.dollars),
                     "share_of_dollars_pct_derived": round(float(r.dollars)/total_amount*100, 2),
                     "distinct_fiscal_years": int(r.fiscal_years), "fy_min": int(r.fy_min), "fy_max": int(r.fy_max)} for r in g.head(20).itertuples()]
    distinct = len(g)
    single = int((g["records"] == 1).sum()); multi = int((g["records"] > 1).sum())
    repeat_dollars = float(g.loc[g["records"] > 1, "dollars"].sum()); single_dollars = float(g.loc[g["records"] == 1, "dollars"].sum())
    def top_share(n):
        return round(float(g.head(n)["dollars"].sum())/total_amount*100, 2), float(g.head(n)["dollars"].sum())
    t1s, t1d = top_share(1); t5s, t5d = top_share(5); t10s, t10d = top_share(10); t20s, t20d = top_share(20)
    orig_fields = list(df.columns)
    df["service_group"] = df["Description_of_Service"].fillna("").map(classify)
    sg = df.groupby("service_group").agg(records=("Amount", "size"), dollars=("Amount", "sum")).reset_index().sort_values("dollars", ascending=False)
    service_groups = [{"group": r.service_group, "records": int(r.records), "dollars": float(r.dollars),
                       "share_of_dollars_pct_derived": round(float(r.dollars)/total_amount*100, 2),
                       "share_of_records_pct_derived": round(int(r.records)/total_records*100, 2)} for r in sg.itertuples()]
    amounts = df["Amount"].dropna()
    stats = {
        "dataset": "Direct_Appropriation_Awards_view (Direct_Appropriation_Awards_tbl), Metropolitan Government of Nashville and Davidson County, ArcGIS FeatureServer table 0, services2.arcgis.com/HdTo6HJqh92wn4D8",
        "snapshot_date": "2026-12-28", "pull_date": "2026-12-28",
        "rows": total_records, "server_count": 268,
        "unit": "one row = one direct appropriation award record as published, with Fiscal_Year_Ending, Grantee_Name, Amount and Description_of_Service as recorded. Grantee names are as recorded and are not merged.",
        "fields": orig_fields,
        "total_amount_dollars": total_amount,
        "amount": {"null": int(df["Amount"].isna().sum()), "zero_rows": int((df["Amount"]==0).sum()), "negative_rows": int((df["Amount"]<0).sum()),
                   "median": float(amounts.median()), "mean": round(float(amounts.mean()), 2), "max": float(amounts.max()), "min": float(amounts.min())},
        "fiscal_year_range": [int(df["Fiscal_Year_Ending"].min()), int(df["Fiscal_Year_Ending"].max())],
        "fiscal_year_counter": {str(k): int(v) for k, v in sorted(collections.Counter(df["Fiscal_Year_Ending"].tolist()).items())},
        "by_fiscal_year": by_fy,
        "distinct_grantee_names_as_recorded": distinct,
        "grantees_with_single_record": single, "grantees_with_single_record_pct_of_grantees_derived": round(single/distinct*100, 1),
        "grantees_with_multiple_records": multi, "grantees_with_multiple_records_pct_of_grantees_derived": round(multi/distinct*100, 1),
        "repeat_grantee_dollars": repeat_dollars, "repeat_grantee_share_of_dollars_pct_derived": round(repeat_dollars/total_amount*100, 2),
        "single_record_grantee_dollars": single_dollars, "single_record_grantee_share_of_dollars_pct_derived": round(single_dollars/total_amount*100, 2),
        "max_records_per_grantee": int(g["records"].max()),
        "top_grantees": top_grantees,
        "concentration": {"top1_dollars": t1d, "top1_share_pct_derived": t1s, "top5_dollars": t5d, "top5_share_pct_derived": t5s,
                          "top10_dollars": t10d, "top10_share_pct_derived": t10s, "top20_dollars": t20d, "top20_share_pct_derived": t20s,
                          "median_award_dollars": float(amounts.median()), "median_dollars_per_grantee_derived": float(g["dollars"].median())},
        "service_group_rules": "Description_of_Service lowercase substring keyword rules, first match wins, in the order listed in service_group_keyword_rules; unmatched descriptions fall in 'Other / not matched by keyword rules'. Groups are a text-pattern grouping of the recorded descriptions, not an official category field (the dataset carries no category field).",
        "service_group_keyword_rules": {label: kws for label, kws in RULES},
        "service_groups": service_groups,
        "description_empty": int((df["Description_of_Service"].fillna("")=="").sum()),
        "human_scale_derived": {"total_per_fiscal_year_average_derived": round(total_amount/len(by_fy), 2),
                                "average_award_dollars_derived": round(total_amount/total_records, 2),
                                "note": "Human scale: total divided by number of fiscal years present and by 268 records; both derived."},
        "comparison_references_labeled": {
            "federal_grants_brief_2026_12_10": {"scope": "Schedule of Federal Grant Awards, expenditures, FY2016-2025 as published in that brief", "total_expenditures_dollars": 2920004908.0, "snapshot_date": "2026-12-10"},
            "state_grants_brief_2026_12_11": {"scope": "Schedule of State Grant Awards, expenditures, FY2016-2024 as published in that brief", "total_expenditures_dollars": 368216114.0, "snapshot_date": "2026-12-11"},
            "vendor_payments_brief_2026_12_09": {"scope": "Metro Vendor Payments, distribution lines, total distribution dollars as published in that brief", "total_distribution_dollars": 12979556260.11, "snapshot_date": "2026-12-09"}
        },
        "comparison_note": "Comparison totals above are from different datasets, scopes and date ranges. They are quoted for scale context only, with scopes labeled, and are never summed with or blended into this brief's total."
    }
    (ROOT / "stats.json").write_text(json.dumps(stats, indent=2))
    print(json.dumps({k: stats[k] for k in ("total_amount_dollars","fiscal_year_range","distinct_grantee_names_as_recorded","concentration")}, indent=2))
    print("top1", top_grantees[0]); print("by_fy", by_fy); print("service", service_groups)

if __name__ == "__main__":
    main()
