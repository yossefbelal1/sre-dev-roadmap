# Market Research Audit & Denominator Reconciliation (`2026-12-12`)

## 1. Sample Limitation & Reproducibility Boundary (Mandatory)
- **Classification:** Purposive, non-probability exploratory snapshot pulled on `2026-12-12`.
- **Limitation:** NOT a statistically representative census of Egypt or global tech hiring. LinkedIn anonymous batch queries hit `HTTP 429` rate limits; bulk capture reflects `Indeed` (`UK/DE/US/EG/UAE/KSA`), `Bayt` (`EG/UAE`), `RemoteOK API`, and `WeWorkRemotely DevOps RSS`.
- **Reproducibility Boundary (`665` Archived vs. `67` Session-Only):** Only **`665` archived input records** (`442` rows across 22 files in `jobspy_raw/*.json` + `223` preserved rows in `public_remote_preserved_223.json` [`219` WWR + `4` RemoteOK]) and the derived **`166` URL-unique clean postings** (`preserved_166_url_audited_jobs.json`) are fully reproducible from this archive. The additional **`67` transient `RemoteOK ?tag=devops|sre|cloud|kubernetes` API rows** (yielding **`6` clean domain hits** included in the `707 -> 171 / 155` session summary `final_clean_market_report.json`) were held in session RAM only (`task-1294`), were not persisted to raw JSON before session exit, and are documented strictly as **session-only, non-archived observations**.

## 2. Exact Mathematical Reconciliation (`707 -> 171 / 166 / 155`)
| Stage | Count | Exact Provenance |
| --- | ---: | --- |
| **Archived Raw / Preserved Inputs** | **`665`** | `442` rows in 22 `jobspy_raw/*.json` files (`283` initial 13 + `159` extra 9) + `223` preserved public-feed rows in `public_remote_preserved_223.json` (`219` WWR + `4` RemoteOK). |
| **Session-Only Non-Archived Observations** | **`67`** | Transient `RemoteOK ?tag=devops\|sre\|cloud\|kubernetes` RAM fetch during `task-1294` (yielded `6` clean domain hits). Not archived raw; treated as session-only observations. |
| **Session RAM Pooled Total (`task-1294`)** | **`707`** | `481` (`deduped_all_jobs`: `258` deduped initial JobSpy + `223` WWR/RemoteOK) + `159` (extra 9 JobSpy) + `67` (session-only RemoteOK tag rows) = `707` *(NOT claimed as a fully archived 707-row raw bundle)*. |
| **Clean Domain-Matched Report (`final_clean_market_report.json`)** | **`171`** | Deduplicated on `(exact job_url OR normalized title|company)` matching `TITLE_INCLUDE` and rejecting `TITLE_EXCLUDE` (`112 Indeed + 16 Bayt + 33 WWR + 10 RemoteOK`). |
| **Usable Skill Descriptions (`overall_skills.n`)** | **`155`** | `171 - 16` Bayt search-card rows whose scraped `description` length was `< 80 chars` (`0 chars`). All keyword `%` use **`n = 155`**. |
| **Preserved URL-Keyed Clean Archive (`preserved_166_url_audited_jobs.json`)** | **`166`** | Preserved on disk (`clean_target_jobs.json` + 22 `jobspy_raw/*.json`, unique non-empty `job_url`): `113 Indeed + 16 Bayt + 33 WWR + 4 RemoteOK` (`150` with descriptions `>= 80 chars` + `16` empty Bayt cards). |
| **Reconciliation Equation (`166` vs `171`)** | Exact | `166 (URL-unique archive) - 1 (DigitalOcean Associate Cloud Support posted across 2 Indeed URLs, merged to 165 by title|company dedup) + 6 (transient RemoteOK ?tag=sre/cloud/kubernetes hits in task-1294 RAM) = 171`. |

## 3. Complete 100% Eligibility Accounting (`n = 166` Preserved Archive, Zero Omitted Rows)
| Category | Count | Share of `166` | Verification Rule & Examples |
| --- | ---: | ---: | --- |
| Egypt Local / Hybrid / Remote-in-Egypt | 25 | 15.1% | Explicit Egypt/Cairo location (`Thndr`, `Henkel`, `SDG Group`, `Capgemini`, `Vodafone VOIS`, `Powerprozesse`, `PwC`, `DXC`). |
| Gulf Benchmarks (UAE / KSA — Non-Egypt) | 14 | 8.4% | Riyadh/Jeddah/Dubai/Abu Dhabi/Sharjah (`13` in initial Gulf regex + `1` Sharjah UAE = `14`). |
| Verified Worldwide Remote (Egypt-Eligible) | 1 | 0.6% | `Jibble Group — Site Reliability Engineer (DevOps)` stating `Headquarters: Worldwide`. |
| EMEA Remote (Requires EOR / Contractor Entity Check) | 2 | 1.2% | `Abnormal — Enterprise Platform Engineer, EMEA`; `Ping Identity — Sr. Director SRE` (EOR/B2B check needed). *(Note: 3 UK-city postings — Canonical, LSEG, Indicium — also mention EMEA but require UK location).* |
| EMEA Tag Residency-Locked Trap (Not Egypt-Eligible) | 1 | 0.6% | `Keeper Security — Senior DevOps Engineer, EMEA` tagged `Anywhere` in RSS while line 3 requires permanent Ireland residency. |
| Explicitly Country/Region-Restricted Remote | 39 | 23.5% | Explicitly locked to `Remote, US`, `Remote, UK`, `Remote, DE`, `USA Only`, `UK Only`, or specific EU/India remote boundaries. |
| On-site / Hybrid Outside Egypt | 58 | 34.9% | Specific US, UK, German, or Indian cities (`London`, `Berlin`, `Austin`, `India`, etc.). |
| Unclassified / Region-Unspecified Remote | 26 | 15.7% | `24` WWR `"Anywhere in the World"` RSS tags + `2` `"Europe"` tags lacking explicit Worldwide HQ or verified EOR proof; counted conservatively as excluded until individually verified. |
| **Total Preserved URL-Audited Sample** | **`166`** | **`100.0%`** | Every single preserved record accounted for. |
