# IRI validation and missed reuse (offline)

OntoReview 1.0.13.

## External-reference defects

| defect | expected status | detected (expected status) | flagged (not valid) |
|---|---|---|---|
| typo | unverified | 45/45 (100%) | 45/45 (100%) |
| class_as_property | type_not_declared | 4/4 (100%) | 4/4 (100%) |
| property_as_class | type_not_declared | 9/9 (100%) | 9/9 (100%) |
| deprecated | deprecated | 7/7 (100%) | 7/7 (100%) |

Negatives (valid references left unchanged): false alarms 0/126 (0%).

Overall (flagged vs. injected + negatives): precision 1.000, recall 1.000, F1 1.000.

| ontology | defects detected | false alarms | seconds |
|---|---|---|---|
| adms | 6/6 (100%) | 0/4 (0%) | 0.04 |
| dcat | 9/9 (100%) | 0/35 (0%) | 0.09 |
| locn | 6/6 (100%) | 0/14 (0%) | 0.03 |
| org | 9/9 (100%) | 0/9 (0%) | 0.06 |
| saref | 8/8 (100%) | 0/8 (0%) | 0.11 |
| sosa | 6/6 (100%) | 0/5 (0%) | 0.04 |
| ssn | 7/7 (100%) | 0/36 (0%) | 0.04 |
| time | 6/6 (100%) | 0/8 (0%) | 0.08 |
| void | 8/8 (100%) | 0/7 (0%) | 0.03 |

## Missed reuse (OR029)

Injected re-created terms: 23. Detected: 23/23 (100%). Original IRI ranked first: 20/23 (87%); among the first three candidates: 23/23 (100%).

OR029 findings on terms that were not injected: 151 (listed in details.md for manual review; they may be genuine missed reuse in the original ontology).
