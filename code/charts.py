#!/usr/bin/env python3
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = pathlib.Path(__file__).resolve().parent.parent
S = json.loads((ROOT / "stats.json").read_text())
CH = ROOT / "charts"
CHAR, AMBER, TEAL = "#2b2b2b", "#d97706", "#0f766e"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#666666"})
def save(fig, name):
    fig.tight_layout(rect=[0, 0, 1, 0.96]); fig.savefig(CH / name, dpi=200, bbox_inches="tight"); plt.close(fig); print(name)

rows = S["by_fiscal_year"]
fig, ax = plt.subplots(figsize=(9, 5.2))
ax.bar([str(r["fiscal_year_ending"]) for r in rows], [r["dollars"]/1e6 for r in rows], color=TEAL)
for i, r in enumerate(rows):
    ax.text(i, r["dollars"]/1e6 + 0.08, f"${r['dollars']/1e6:.2f}M\n({r['records']} records)", ha="center", fontsize=8)
ax.set_ylabel("Award dollars (millions)")
ax.set_xlabel("Fiscal year ending (as recorded)")
ax.set_title("Nashville direct appropriation awards by fiscal year\nScope: Direct Appropriation Awards table only (268 records, pull 2026-12-28)", loc="left")
save(fig, "chart_by_fiscal_year.png")

rows = list(reversed(S["top_grantees"][:10]))
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.barh([r["grantee_name_as_recorded"][:52] for r in rows], [r["dollars"]/1000 for r in rows], color=AMBER)
for i, r in enumerate(rows):
    ax.text(r["dollars"]/1000 + 8, i, f"${r['dollars']:,.0f} ({r['records']} records)", va="center", fontsize=8)
ax.set_xlabel("Award dollars (thousands)")
ax.set_title("Top 10 grantees by dollars (names as recorded, not merged)\nScope: Direct Appropriation Awards table only (268 records)", loc="left")
ax.set_xlim(0, max(r["dollars"]/1000 for r in rows) * 1.50)
save(fig, "chart_top_grantees.png")

fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
c = S["concentration"]
axes[0].bar(["Top 1", "Top 5", "Top 10", "Top 20"], [c["top1_share_pct_derived"], c["top5_share_pct_derived"], c["top10_share_pct_derived"], c["top20_share_pct_derived"]], color=[CHAR, AMBER, TEAL, TEAL])
axes[0].set_ylabel("Percent of total dollars (derived)")
axes[0].set_title("Concentration by grantee rank")
for i, v in enumerate([c["top1_share_pct_derived"], c["top5_share_pct_derived"], c["top10_share_pct_derived"], c["top20_share_pct_derived"]]):
    axes[0].text(i, v + 1.2, f"{v:.1f}%", ha="center")
axes[0].set_ylim(0, 100)
sg = S["service_groups"]
axes[1].barh([s["group"][:38] for s in reversed(sg)], [s["dollars"]/1000 for s in sg][::-1], color=TEAL)
axes[1].set_xlabel("Award dollars (thousands)")
axes[1].set_title("Dollars by service-description keyword group\n(transparent rules in methods; not an official category)")
fig.suptitle("Nashville direct appropriations: concentration and service grouping\nScope: Direct Appropriation Awards table only (268 records)")
save(fig, "chart_concentration_service.png")

fig, ax = plt.subplots(figsize=(9, 4.8))
sg = list(reversed(S["service_groups"]))
ax.barh([s["group"][:44] for s in sg], [s["records"] for s in sg], color=CHAR)
for i, s in enumerate(sg):
    ax.text(s["records"] + 1, i, f"{s['records']} records, ${s['dollars']:,.0f}", va="center", fontsize=8)
ax.set_xlabel("Records")
ax.set_title("Records by service-description keyword group\nScope: Description_of_Service text, keyword rules in methods; remainder is Other", loc="left")
ax.set_xlim(0, max(s["records"] for s in sg) * 1.45)
save(fig, "chart_service_groups.png")
