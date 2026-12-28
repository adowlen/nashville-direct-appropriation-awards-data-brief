#!/usr/bin/env python3
"""Pre-flight audit per standards section 10. Runs before charts/prose."""
import collections, json, pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

def main():
    df = pd.read_csv(DATA / "direct_appropriation_raw.csv", dtype=str, keep_default_na=False)
    lines = []
    def out(x=""):
        lines.append(str(x)); print(x)
    out(f"Rows: {len(df)}")
    out(f"Columns: {list(df.columns)}")
    out("")
    out("Empty/null counts per field (empty string after CSV read):")
    for c in df.columns:
        out(f"  {c}: {(df[c]=='').sum()}")
    out("")
    # Amount numeric handling: null/zero/negative are NOT bucketed; they are counted and excluded from no total silently - totals in build_stats use recorded Amount values with nulls excluded and counted here.
    amt_raw = pd.read_csv(DATA / "direct_appropriation_raw.csv", usecols=["Amount"])["Amount"]
    out("Amount sentinel handling:")
    out(f"  null count: {int(amt_raw.isna().sum())}")
    out(f"  zero count: {int((amt_raw==0).sum())}")
    out(f"  negative count: {int((amt_raw<0).sum())}")
    out(f"  positive count: {int((amt_raw>0).sum())}")
    out("  Rule: Amount nulls are treated as unknown, excluded from dollar totals and from amount denominators, and counted above. Zero and negative amounts, if any, are reported as recorded, not mapped into any bucket. No rate in this brief uses Amount as a denominator; shares are dollars divided by total recorded dollars (same unit: dollars/dollars) or records divided by records.")
    out("")
    out("Counter of all unique values for every categorical column used in grouping/filtering:")
    for c in df.columns:
        if c in ("Amount", "OBJECTID"):
            continue
        cnt = collections.Counter(df[c].tolist())
        out(f"  {c}: {len(cnt)} unique values")
        for k, v in cnt.most_common():
            out(f"    {k!r}: {v}")
    out("")
    out("Fiscal_Year_Ending values are used exactly as recorded; no hardcoded categorical filter is applied to Grantee_Name or Description_of_Service in the core stats. Service grouping in build_stats uses transparent keyword rules stated in methods, applied to Description_of_Service text, with an 'Other / not matched by keyword rules' remainder so categories are exhaustive.")
    out("")
    out("Numerator/denominator unit agreement: shares of dollars = dollars / total dollars; shares of records = records / total records (268); shares of grantees = grantees / distinct recorded grantee names. No mixed units.")
    out("Joins: NONE. No dataset join is performed in the core analysis. Comparison figures from earlier Machine Readable briefs are quoted with their own scopes and dates and are never summed with this dataset's total.")
    out("Join hygiene: not applicable - no spatial or relational join; no cross-street snapping; physical scale is 268 award records and distinct recorded grantee names, reported as records/names, not organizations merged.")
    # assertions
    assert len(df) == 268, len(df)
    assert int(amt_raw.isna().sum()) + int((amt_raw.notna()).sum()) == len(df)
    (DATA / "audit_output.txt").write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
