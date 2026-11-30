# Skill demand in US federal data and IT postings

- Postings: 553; extracted phrases: 36,618 (66.2 per posting)
- Linked to ESCO at cosine >= 0.75 (one-word phrases >= 0.85): 8,827 (24%)
- Model: jjzha/jobspanbert-base-cased; linker: sentence-transformers/all-mpnet-base-v2
- Removed before linking: 6,022 spans in 45 template sentences (repeated in >= 5% of postings)
- Share = postings that mention the skill at least once.

## Top skills (things people do)

| # | ESCO skill | Postings | Share |
| --- | --- | --- | --- |
| 1 | solve problems | 79 | 14% |
| 2 | satisfy customers | 77 | 14% |
| 3 | troubleshoot | 65 | 12% |
| 4 | provide technical expertise | 63 | 11% |
| 5 | maintain relationship with customers | 58 | 10% |
| 6 | work in an organised manner | 52 | 9% |
| 7 | plan | 42 | 8% |
| 8 | provide high quality customer service | 40 | 7% |
| 9 | solve technical problems | 40 | 7% |
| 10 | develop strategy to solve problems | 40 | 7% |
| 11 | manage time | 40 | 7% |
| 12 | provide cost benefit analysis reports | 39 | 7% |
| 13 | synthesise information | 37 | 7% |
| 14 | ensure conformity to specifications | 37 | 7% |
| 15 | think creatively | 36 | 7% |

## Top knowledge (things people know)

| # | ESCO skill | Postings | Share |
| --- | --- | --- | --- |
| 1 | computer technology | 278 | 50% |
| 2 | cyber security | 134 | 24% |
| 3 | statistics | 114 | 21% |
| 4 | mathematics | 90 | 16% |
| 5 | computer science | 81 | 15% |
| 6 | customer service | 75 | 14% |
| 7 | knowledge management | 74 | 13% |
| 8 | data science | 67 | 12% |
| 9 | computer engineering | 64 | 12% |
| 10 | operational research | 60 | 11% |
| 11 | database management systems | 58 | 10% |
| 12 | risk management | 56 | 10% |
| 13 | cloud technologies | 42 | 8% |
| 14 | maintenance operations | 35 | 6% |
| 15 | system design | 34 | 6% |

## By job-series group

### IT Management (2210): 471 postings

| # | ESCO skill | Postings | Share | 95% interval |
| --- | --- | --- | --- | --- |
| 1 | computer technology | 269 | 57% | 53% to 62% |
| 2 | cyber security | 131 | 28% | 24% to 32% |
| 3 | customer service | 75 | 16% | 13% to 19% |
| 4 | satisfy customers | 75 | 16% | 13% to 20% |
| 5 | knowledge management | 74 | 16% | 13% to 19% |
| 6 | solve problems | 72 | 15% | 12% to 19% |
| 7 | troubleshoot | 63 | 13% | 10% to 16% |
| 8 | statistics | 61 | 13% | 10% to 16% |
| 9 | maintain relationship with customers | 58 | 12% | 9% to 15% |
| 10 | computer engineering | 53 | 11% | 9% to 14% |

### Data & analytics (1515, 1530, 1550, 1560): 54 postings

| # | ESCO skill | Postings | Share | 95% interval |
| --- | --- | --- | --- | --- |
| 1 | statistics | 47 | 87% | 78% to 94% |
| 2 | mathematics | 43 | 80% | 69% to 89% |
| 3 | computer science | 27 | 50% | 37% to 63% |
| 4 | data science | 20 | 37% | 24% to 50% |
| 5 | operational research | 18 | 33% | 20% to 44% |
| 6 | machine learning | 16 | 30% | 19% to 43% |
| 7 | apply scientific methods | 10 | 19% | 9% to 28% |
| 8 | database management systems | 10 | 19% | 9% to 30% |
| 9 | provide technical expertise | 9 | 17% | 7% to 26% |
| 10 | economics | 9 | 17% | 7% to 28% |

### Other series: 28 postings

| # | ESCO skill | Postings | Share | 95% interval |
| --- | --- | --- | --- | --- |
| 1 | computer science | 8 | 29% | 14% to 46% |
| 2 | computer engineering | 7 | 25% | 11% to 43% |
| 3 | electronics | 7 | 25% | 11% to 39% |
| 4 | mathematics | 7 | 25% | 11% to 43% |
| 5 | systems theory | 6 | 21% | 7% to 39% |
| 6 | ICT system integration | 6 | 21% | 7% to 36% |
| 7 | statistics | 6 | 21% | 7% to 36% |
| 8 | hydraulics | 6 | 21% | 7% to 36% |
| 9 | soil mechanics | 6 | 21% | 7% to 36% |
| 10 | chemistry | 6 | 21% | 7% to 36% |

## Most common phrases without an ESCO link

These show where ESCO or the linker has gaps (often tool names or very specific duties).

- it-related (161)
- federal (129)
- development (93)
- federal service (88)
- testing (82)
- management (75)
- planning (73)
- security (73)
- engineering (69)
- systems (67)
- it certification (65)
- oral communication (60)
- analysis (50)
- degree (49)
- software (48)
