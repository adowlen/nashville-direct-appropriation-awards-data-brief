# Reviewer notes

Thesis (recorded BEFORE analysis, 2026-12-28, from Alex's pick 2026-12-27 for 2026-12-28): Nashville's direct appropriation awards are Metro's own discretionary grants, distinct in scope from federal and state intergovernmental grants and vendor payments, and their distribution by grantee, fiscal year, and self-described service shows how concentrated that discretionary money is with repeat grantees.

Claims most likely to be challenged, incomplete checks, and surprising finding: completed after analysis; see the sections added below in this file and verification.md.

## Post-analysis notes

(Pending - filled after analysis from stats.json.)
Claims most likely to be challenged:
- The top-grantee share. Regional Transportation Authority at $29,939,400 (48.09 percent, derived) dominates the table. A challenger could say a recurring regional transportation recipient does not belong in the same frame as community grants. The brief does not remove it or reframe it: it reports the table as published, names the program-mix alternative as the strongest alternative explanation in "What this might mean," and gives the next-largest grantees so the rest of the distribution is visible.
- Coverage of the table. Record counts fall from 25 in 2019 and 2020 to 11 in 2024, 2025, and 2026. The brief reports the counts as recorded and flags in "What this might mean" that the pattern could reflect what the table publishes, not only what was awarded. The dataset page documents no coverage rule we could verify.
- Grantee names as recorded. "Nashville Area Chamber of Commerce Partnership 2020" and "Partnership 2010" are separate recorded names, as are other possible variants; distinct names (62), repeat counts, and concentration follow recorded names, stated in the brief. Merging the Chamber pair would not change the top grantee or the headline shares materially (combined $4,250,000 would rank second), but the brief does not merge.
- The service keyword grouping. It is our text pattern, not an official category (the dataset has none). Rules are printed in Methods and stats.json, the Other remainder is exhaustive, and the brief states at the finding that the Community group's dollar lead comes from the Regional Transportation Authority's transportation and commuter descriptions.

Methods checks that could not be completed:
- Coverage definition of the published table: the FeatureServer metadata does not state whether every direct appropriation Metro made in each fiscal year is included, so completeness by year cannot be verified. Flagged in the brief's alternative explanations.
- Whether Amount is the awarded amount, the disbursed amount, or both over time: the table carries no field definition beyond its name in the metadata available through the FeatureServer, so the brief calls values "Amount as recorded" in Methods and does not claim disbursement.
- Exposure denominators (Metro budget totals, applications received): not in the dataset; no share-of-budget or success-rate figure is computed.

Surprising finding: the scale of the top line. One grantee name holds 48.09 percent of all recorded dollars and appears in all 18 fiscal years, while the median award is $100,000 and the second-largest name holds 5.38 percent. Also, the fiscal year with the most dollars (2022, $5,771,200) owes much of its lead to a single record, the table's largest at $2,508,000 (Mental Health Co-op, 1 record).

Agency flag: the "Who can act" section names the Metropolitan Council and the Metro Department of Finance as the lever holders, in the standard actionable sense used by every brief. No finding characterizes a named agency's or official's conduct, motive, or competence. The Regional Transportation Authority is named as a grantee of record, which is a dataset fact, flagged here for extra care per the standards.
