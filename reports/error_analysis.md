# Error analysis and significance tests

Predictions from `reports/predictions_final.json` (repo commit f7c6928, seed 42). Made by `scripts/error_analysis.py`.

## 1. Scores recomputed from the saved predictions

| Model | Test set | Strict F1 | Partial F1 |
| --- | --- | --- | --- |
| B0 | SkillSpan test | 0.372 | 0.466 |
| B0 | USAJOBS (ours) | 0.107 | 0.246 |
| B1 | SkillSpan test | 0.549 | 0.758 |
| B1 | USAJOBS (ours) | 0.372 | 0.649 |
| M1 | SkillSpan test | 0.569 | 0.766 |
| M1 | USAJOBS (ours) | 0.374 | 0.649 |
| M2 | SkillSpan test | 0.356 | 0.470 |
| M2 | USAJOBS (ours) | 0.303 | 0.465 |

## 2. What happens to each gold span

Each gold span is *correct* (exact match), a *boundary* error (same label overlaps, but start or end differ), *wrong label*, or *missed* (nothing overlaps). *Spurious* = predictions that overlap no gold span.

| Model | Test set | Gold spans | Correct | Boundary | – too short | – too long | – shifted | Wrong label | Missed | Spurious |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0 | SkillSpan test | 2265 | 675 (30%) | 188 (8%) | 136 | 49 | 3 | 96 (4%) | 1306 (58%) | 397 |
| B0 | USAJOBS (ours) | 293 | 20 (7%) | 26 (9%) | 26 | 0 | 0 | 16 (5%) | 231 (79%) | 18 |
| B1 | SkillSpan test | 2265 | 1286 (57%) | 578 (26%) | 261 | 300 | 17 | 75 (3%) | 326 (14%) | 395 |
| B1 | USAJOBS (ours) | 293 | 129 (44%) | 101 (34%) | 75 | 21 | 5 | 6 (2%) | 57 (19%) | 101 |
| M1 | SkillSpan test | 2265 | 1358 (60%) | 556 (25%) | 234 | 302 | 20 | 66 (3%) | 285 (13%) | 416 |
| M1 | USAJOBS (ours) | 293 | 132 (45%) | 103 (35%) | 77 | 20 | 6 | 9 (3%) | 49 (17%) | 100 |
| M2 | SkillSpan test | 2265 | 1047 (46%) | 407 (18%) | 136 | 255 | 16 | 347 (15%) | 464 (20%) | 1749 |
| M2 | USAJOBS (ours) | 293 | 114 (39%) | 66 (23%) | 38 | 24 | 4 | 30 (10%) | 83 (28%) | 168 |

## 3. Are the differences real? Paired bootstrap

Both models are scored on the same 10,000 resamples of sentences. A difference is significant at the 5% level when its 95% interval does not include 0.

| Comparison | Test set | F1 | Difference | 95% interval | p-value | Significant? |
| --- | --- | --- | --- | --- | --- | --- |
| M1 vs B1 | SkillSpan test | strict | +0.020 | [+0.001, +0.039] | 0.042 | yes |
| M1 vs B1 | SkillSpan test | partial | +0.008 | [-0.005, +0.021] | 0.216 | no |
| M1 vs B1 | USAJOBS (ours) | strict | +0.002 | [-0.035, +0.039] | 0.945 | no |
| M1 vs B1 | USAJOBS (ours) | partial | -0.001 | [-0.035, +0.035] | 0.962 | no |
| M1 vs M2 | SkillSpan test | strict | +0.213 | [+0.185, +0.242] | < 0.001 | yes |
| M1 vs M2 | SkillSpan test | partial | +0.295 | [+0.270, +0.321] | < 0.001 | yes |
| M1 vs M2 | USAJOBS (ours) | strict | +0.071 | [+0.012, +0.132] | 0.020 | yes |
| M1 vs M2 | USAJOBS (ours) | partial | +0.184 | [+0.127, +0.243] | < 0.001 | yes |
| M1 vs B0 | SkillSpan test | strict | +0.197 | [+0.171, +0.223] | < 0.001 | yes |
| M1 vs B0 | SkillSpan test | partial | +0.300 | [+0.275, +0.325] | < 0.001 | yes |
| M1 vs B0 | USAJOBS (ours) | strict | +0.267 | [+0.189, +0.345] | < 0.001 | yes |
| M1 vs B0 | USAJOBS (ours) | partial | +0.403 | [+0.317, +0.490] | < 0.001 | yes |
| B1 vs M2 | SkillSpan test | strict | +0.193 | [+0.166, +0.221] | < 0.001 | yes |
| B1 vs M2 | SkillSpan test | partial | +0.287 | [+0.262, +0.313] | < 0.001 | yes |
| B1 vs M2 | USAJOBS (ours) | strict | +0.070 | [+0.005, +0.135] | 0.033 | yes |
| B1 vs M2 | USAJOBS (ours) | partial | +0.185 | [+0.121, +0.248] | < 0.001 | yes |

## 4. JobSpanBERT errors on our USAJOBS set: random examples

| Error | Label | Gold (our annotation) | JobSpanBERT |
| --- | --- | --- | --- |
| boundary, too long | Knowledge | “Public Key Infrastructure” | “Public Key Infrastructure (” |
| boundary, shifted | Skill | “protection measures for aircraft platforms , avionics , mission systems , flight controls , and onboard networks / data buses” | “define security-relevant interfaces , attack surfaces , and protection measures” |
| boundary, too short | Skill | “analyzes information and makes correct inferences or draws accurate conclusions” | “makes correct inferences or” |
| boundary, too short | Skill | “Manages the COMSEC Account Manager ( CAM ) and Key Management Infrastructure ( KMI ) Management Client ( MGC ) Node” | “Manages the COMSEC Account Manager” |
| boundary, too short | Knowledge | “the role intelligence plays throughout a weapon system's lifecycle” | “system's” |
| missed | Skill | “Utilizing simulations , mathematical optimizations and other Stochastic-processing models” | – |
| missed | Knowledge | “develop analytical stories” | – |
| missed | Knowledge | “system modernization” | – |
| missed | Skill | “Reasoning” | – |
| missed | Knowledge | “Analyze data” | – |
| spurious | Knowledge | – | “GS-12” |
| spurious | Knowledge | – | “survey” |
| spurious | Knowledge | – | “protection” |
| spurious | Knowledge | – | “System Development” |
| spurious | Skill | – | “design” |
| wrong label | Knowledge | “official statistics” | “improve the quality , timeliness , efficiency , or relevance of official statistics” |
| wrong label | Knowledge | “statistical applications” | “constructs statistical applications” |
| wrong label | Knowledge | “data quality” | “improve data quality , accessibility” |
| wrong label | Knowledge | “security awareness” | “awareness” |
| wrong label | Skill | “naval aviation weapon systems , or similarly complex cyber-physical systems” | “naval aviation weapon systems” |
