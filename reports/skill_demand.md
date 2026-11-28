# Skill demand in US federal data and IT postings

- Postings: 431; extracted phrases: 28,883 (67.0 per posting)
- Linked to ESCO at cosine >= 0.75 (one-word phrases >= 0.85): 6,927 (24%)
- Model: jjzha/jobspanbert-base-cased; linker: sentence-transformers/all-mpnet-base-v2
- Removed before linking: 4,351 spans in 49 template sentences (repeated in >= 5% of postings)
- Share = postings that mention the skill at least once.

## Top skills (things people do)

| # | ESCO skill | Postings | Share |
| --- | --- | --- | --- |
| 1 | troubleshoot | 59 | 14% |
| 2 | solve problems | 55 | 13% |
| 3 | maintain relationship with customers | 49 | 11% |
| 4 | plan | 47 | 11% |
| 5 | satisfy customers | 46 | 11% |
| 6 | provide technical expertise | 42 | 10% |
| 7 | work in an organised manner | 42 | 10% |
| 8 | develop strategy to solve problems | 42 | 10% |
| 9 | communicate with customers | 36 | 8% |
| 10 | solve technical problems | 35 | 8% |
| 11 | ensure conformity to specifications | 34 | 8% |
| 12 | provide cost benefit analysis reports | 33 | 8% |
| 13 | manage time | 33 | 8% |
| 14 | provide high quality customer service | 32 | 7% |
| 15 | synthesise information | 31 | 7% |

## Top knowledge (things people know)

| # | ESCO skill | Postings | Share |
| --- | --- | --- | --- |
| 1 | computer technology | 187 | 43% |
| 2 | cyber security | 100 | 23% |
| 3 | statistics | 89 | 21% |
| 4 | mathematics | 71 | 16% |
| 5 | computer science | 62 | 14% |
| 6 | customer service | 57 | 13% |
| 7 | computer engineering | 53 | 12% |
| 8 | risk management | 53 | 12% |
| 9 | data science | 51 | 12% |
| 10 | operational research | 46 | 11% |
| 11 | database management systems | 43 | 10% |
| 12 | cloud technologies | 33 | 8% |
| 13 | ICT system integration | 30 | 7% |
| 14 | knowledge management | 29 | 7% |
| 15 | machine learning | 28 | 6% |

## By job-series group

### IT Management (2210): 364 postings

| # | ESCO skill | Postings | Share | 95% interval |
| --- | --- | --- | --- | --- |
| 1 | computer technology | 179 | 49% | 44% to 54% |
| 2 | cyber security | 97 | 27% | 22% to 31% |
| 3 | troubleshoot | 57 | 16% | 12% to 19% |
| 4 | customer service | 57 | 16% | 12% to 20% |
| 5 | solve problems | 52 | 14% | 11% to 18% |
| 6 | maintain relationship with customers | 49 | 13% | 10% to 17% |
| 7 | risk management | 49 | 13% | 10% to 17% |
| 8 | statistics | 44 | 12% | 9% to 16% |
| 9 | computer engineering | 44 | 12% | 9% to 15% |
| 10 | plan | 44 | 12% | 9% to 16% |

### Data & analytics (1515, 1530, 1550, 1560): 45 postings

| # | ESCO skill | Postings | Share | 95% interval |
| --- | --- | --- | --- | --- |
| 1 | statistics | 40 | 89% | 80% to 96% |
| 2 | mathematics | 37 | 82% | 71% to 91% |
| 3 | computer science | 22 | 49% | 36% to 64% |
| 4 | data science | 16 | 36% | 22% to 49% |
| 5 | operational research | 16 | 36% | 22% to 49% |
| 6 | machine learning | 12 | 27% | 13% to 40% |
| 7 | apply scientific methods | 10 | 22% | 11% to 36% |
| 8 | public administration | 8 | 18% | 9% to 29% |
| 9 | provide technical expertise | 7 | 16% | 7% to 27% |
| 10 | database management systems | 7 | 16% | 7% to 27% |

### Other series: 22 postings

| # | ESCO skill | Postings | Share | 95% interval |
| --- | --- | --- | --- | --- |
| 1 | systems theory | 6 | 27% | 9% to 45% |
| 2 | ICT system integration | 5 | 23% | 5% to 41% |
| 3 | statistics | 5 | 23% | 9% to 41% |
| 4 | fluid mechanics | 5 | 23% | 5% to 41% |
| 5 | heat transfer processes | 5 | 23% | 5% to 41% |
| 6 | soil mechanics | 5 | 23% | 5% to 41% |
| 7 | electronics | 5 | 23% | 5% to 41% |
| 8 | computer science | 5 | 23% | 5% to 41% |
| 9 | hydraulics | 5 | 23% | 5% to 41% |
| 10 | mathematics | 5 | 23% | 5% to 41% |

## Most common phrases without an ESCO link

These show where ESCO or the linker has gaps (often tool names or very specific duties).

- federal service (104)
- it-related (80)
- management (69)
- systems (67)
- security (66)
- development (64)
- planning (61)
- testing (53)
- sector (53)
- federal (53)
- engineering (48)
- operations (46)
- private or (40)
- implementation (39)
- software (38)
