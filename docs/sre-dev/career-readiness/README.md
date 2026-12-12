---
title: "Career Readiness & Evidence Gates"
sidebar_label: "Career Readiness"
sidebar_position: 4
description: "Evidence-Gate-driven job readiness (Execute + Explain + Troubleshoot), dated purposive market research snapshot, CV evolution, and job tracking loop."
toc_max_heading_level: 3
---

import {JobReadinessMatrix} from '@site/src/components/SreDev/JobReadinessMatrix';
import {
  EFFORT_HOURS_BREAKDOWN,
  MARKET_RESEARCH_SNAPSHOT_2026_12_12,
  THREE_MARKET_MOBILITY_MATRIX,
} from '@site/src/data/sreDevData';

> **Governing Principle:** Employability begins early in parallel — **NOT** after Module 7 or AI Infrastructure specialization — **and is strictly unlocked by verifiable Evidence Gates (`R0 -> R5`), never by module titles or video checklists.**

---

## 1. Evidence-Gate Career Progression (`Execute + Explain + Troubleshoot`)

Each gate maps directly to target job families only when you can execute the implementation cleanly, explain the underlying design and failure paths, and diagnose injected faults independently:

<JobReadinessMatrix />

---

## 2. Purposive Market Research Governance (`2026-12-12` Snapshot)

### Methodological Boundaries & Denominator Reconciliation (`665` Archived + `67` Session-Only -> `166 / 171 / 155`)
- **Sample Classification:** **Purposive, non-probability exploratory sample** pulled on `2026-12-12` — **NOT** a statistically representative census of the Egyptian or global labor market. Anonymous `LinkedIn` batch scraping hit `HTTP 429`; pooled capture reflects multi-country `Indeed`, `Bayt`, `RemoteOK API`, and `WeWorkRemotely DevOps RSS`.
- **Reproducibility Boundary (`665` Archived vs. `67` Session-Only):** We do **NOT** present all `707` session-pooled records as a fully reproducible archived dataset. Preserved on disk are **`665` input records** (`442` rows across 22 raw JobSpy files in `static/research/2026-12-12/jobspy_raw/*.json` + `223` preserved public-feed rows in `public_remote_preserved_223.json` [`219` WWR + `4` RemoteOK]), reproducing **`166` URL-unique clean rows**. An additional **`67` transient `RemoteOK ?tag=devops|sre|cloud|kubernetes` API rows** (`6` of which passed clean filtering) were observed only in RAM during the `2026-12-12` session (`task-1294`) without raw persistence and are documented strictly as **session-only, non-archived observations**.
- **Exact Denominator Reconciliation (Every Record Accounted For):**
  - **`166` Archived URL-Audited Clean Rows (`preserved_166_url_audited_jobs.json`):** Derived strictly from preserved files on disk (`113 Indeed + 16 Bayt + 33 WeWorkRemotely + 4 RemoteOK`; `150` with `>= 80`-char descriptions + `16` empty Bayt cards).
  - **`171` Session Clean Domain-Matched Rows (`final_clean_market_report.json`):** `166` (archived URL-unique) `- 1` (`DigitalOcean` duplicate title+company across 2 Indeed URLs -> `165`) `+ 6` (session-only non-archived `RemoteOK ?tag=...` clean hits) **`= 171`** (`112 Indeed + 16 Bayt + 33 WWR + 10 RemoteOK`).
  - **`155` Analyzed Descriptions (`overall_skills.n = 155`):** `171` minus **`16` Bayt search cards** whose scraped `description` length was `< 80 chars` (`0 chars`). All keyword frequency percentages are computed over **`n = 155`** full descriptions *(and small buckets such as `entry_junior_assoc n = 9` or `cloud_ops n = 3` are directional notes only)*.
- **In-Repo Preserved Project Archive (`static/research/2026-12-12/`):**
  - [Research Manifest JSON](pathname:///sre-dev-roadmap/research/2026-12-12/research_manifest_2026-12-12.json) · [223 Public-Feed Preserved JSON](pathname:///sre-dev-roadmap/research/2026-12-12/public_remote_preserved_223.json) · [166-Row URL Audit JSON](pathname:///sre-dev-roadmap/research/2026-12-12/preserved_166_url_audited_jobs.json) · [171/155 Skill Report JSON](pathname:///sre-dev-roadmap/research/2026-12-12/final_clean_market_report.json) · [Denominator & Eligibility Reconciliation Note](pathname:///sre-dev-roadmap/research/2026-12-12/AUDIT_RECONCILIATION.md) (plus all 22 raw JobSpy files in `static/research/2026-12-12/jobspy_raw/`).

### Egypt Eligibility Verification Protocol (`100%` of `n = 166` Accounted For)
Never trust broad RSS labels like `"Anywhere in the World"` or `"EMEA"` without checking residency clauses inside the body text. In our `2026-12-12` pull, **`Keeper Security — Senior DevOps Engineer, EMEA`** was tagged `Anywhere` in RSS metadata while line 3 of the posting explicitly stated: *"Qualified candidates must permanently reside in Ireland."*

| Eligibility Audit Category (`n = 166` Preserved Archive, Sums to `166 / 100%`) | Count | % of `166` | Verified Examples / Conservative Audit Rule |
| --- | ---: | ---: | --- |
| **Egypt Local / Hybrid / Remote-in-Egypt** | **`25`** | `15.1%` | `Thndr` DevOps, `Henkel` Platform (IDP & K8s), `SDG Group` vLLM/LiteLLM, `Capgemini`, `Vodafone VOIS`, `PwC` Cloud Intern, `DXC`, `Powerprozesse` (100% Remote) |
| **Gulf Benchmarks (UAE / Saudi Arabia — Non-Egypt)** | **`14`** | `8.4%` | `Squadio` MLOps (Riyadh), `Avanade` AIOps/LLMOps (Dubai), `BlackStone eIT` AI Platform (Dubai), `+1` Sharjah UAE DevOps posting |
| **Verified Worldwide Remote (Egypt-Eligible)** | **`1`** | `0.6%` | `Jibble Group` — Site Reliability Engineer (DevOps), explicit `Headquarters: Worldwide` |
| **EMEA Remote (Requires EOR / Contractor Entity Check)** | **`2`** | `1.2%` | `Abnormal` (Enterprise Platform, EMEA) & `Ping Identity` (Sr. Director SRE) — EOR/B2B check needed *(3 UK-city EMEA roles counted under city on-site below)* |
| **EMEA Title/Tag Residency-Locked Trap (Excluded)** | **`1`** | `0.6%` | `Keeper Security — Senior DevOps Engineer, EMEA` (`Anywhere` RSS tag overridden by Ireland residency requirement) |
| **Explicitly Country/Region-Restricted Remote (Excluded)** | **`39`** | `23.5%` | Explicit `Remote, US`, `Remote, UK`, `Remote, DE`, `USA Only`, `UK Only`, or regional/EU permit locks |
| **On-site / Hybrid Outside Egypt (Excluded)** | **`58`** | `34.9%` | Explicit non-Egypt cities (`London`, `Berlin`, `Austin`, `Santa Clara`, `India`, etc.) |
| **Unclassified / Region-Unspecified Remote (Excluded conservatively)** | **`26`** | `15.7%` | `24` WWR `"Anywhere in the World"` RSS tags + `2` `"Europe"` listings lacking explicit Worldwide HQ or verified EOR proof |
| **Total Preserved URL-Audited Sample** | **`166`** | **`100.0%`** | Zero omitted or unverified rows counted as Egypt-eligible |

### Within-Sample Directional Signals (Do Not Generalize Globally)
- **Non-Senior DevOps (`n=48` in sample):** Highlighted `CI/CD (85.4%)`, `Security/IAM/Secrets (85.4%)`, `Observability (79.2%)`, `Terraform (77.1%)`, `Troubleshooting/SRE (66.7%)`, `Python (62.5%)`, `Git (60.4%)`, `AWS (56.2%)`, `Networking (56.2%)`, `Kubernetes (54.2%)`, `Docker (52.1%)` — whereas `IDP/Crossplane/Backstage` (`2.1%`) and `GPU/vLLM` (`2.1%`) were rare at entry/early-mid stages.
- **Entry / Junior / Associate / Cloud Ops (`n=9` small sample caveat):** `88.9%` (`8/9`) stressed troubleshooting & incident response; explicit `Junior/Associate/Intern` titles were only **`4.7%` (`8/171`)** across the pooled sample. Practical takeaway: prepare for both local Cairo/hybrid early-career entry (`Cloud Support / Linux Ops / Junior DevOps`) and selective EMEA/Worldwide remote applications once `Gate R1-R2` proofs exist.
- **Platform Sample (`n=29`) & AI Platform Sample (`n=24`):** `Platform` roles jumped to `96.6%` Security/IAM, `37.9%` GitOps/Argo CD, `44.8%` Go, and `31.0%` IDP/Self-Service; `AI Platform` roles concentrated `87.5%` K8s & Observability, `79.2%` AI Tooling/LLMOps, and `45.8%` GPU/vLLM/Inference.
- **Mandatory Refresh Rule:** Re-run the live `job-market-analyst` scrape against `20–30` live Cairo/EMEA target postings at `Gate R1` and `Gate R2` rather than trusting older snapshots.

---

## 3. CV Evolution, Application Tracker & Interview Feedback Loop

1. **Progressive ATS CV Versions (No Fake Production Claims):**
   - `CV v0.5` (`Gate R0`): Linux/Network RCA, Bash, Python System Inspector, Git/Docker CLI.
   - `CV v1.0` (`Gate R1`): FastAPI + pytest error paths + separated `gitleaks` & `Trivy` CI gates + ADRs (`Start weekly targeted applications`).
   - `CV v2.0` (`Gate R3`): Kind K8s + Telemetry Grafana + Terraform AWS VPC/IAM + Secrets + Loki/trace_id + Cost teardown proofs.
   - `CV v3.0` (`Gate R5`): Full Argo CD GitOps + Kyverno + SLOs/Postmortem/DR + Standalone Platform Capstone.
2. **Minimum GitHub Portfolio Standard per Featured Repo:**
   - Architecture/request-flow diagram, clean reproducible local run/test steps, passing CI run link showing failure-test coverage, and `docs/adr/` trade-off notes.
3. **Structured Job Tracker & Interview Gap-Closure Loop:**
   - Track: `Company | Role | Source | Egypt-Eligibility Verified? | CV Version | Funnel Stage | Unanswered Questions -> Linked Lab Fix`. Never blast generic Easy Apply forms without targeting the JD stack.

---

## 4. Decomposed Effort Hours (`Readiness Window != Time-to-Offer`)

*(No fixed weekly hour assumption is treated as guaranteed. Actual calendar time scales with real hours spent debugging and building — and **Application Readiness** is explicitly separated from **Time-to-Offer**, which depends on market conditions and interview conversion.)*

| Phase | Study | Labs / Drills | Project | Debug & Quiz | Review / ADRs / Interview | Estimated Focused Band |
| --- | --- | --- | --- | --- | --- | --- |
| **M1 Remainder (`Track A+B`)** | 1-2h | 1-2h | 1-2h | 1h | 2-3h | **6-10h** |
| **M2 Remainder (`Track A+B -> Gate R0`)** | 10-14h | 14-22h | 10-15h | 4-6h | 6-8h | **44-65h** |
| **M3 (`+ HiveBox P3 -> Gate R1`)** | 8-12h | 12-16h | 12-18h | 5-8h | 5-8h | **42-62h** |
| **M4 (`+ HiveBox P4 -> Gate R2`)** | 14-20h | 20-28h | 16-24h | 8-12h | 7-10h | **65-94h** |
| **M5 (`+ HiveBox P5 -> Gate R3`)** | 14-20h | 24-34h | 20-30h | 8-12h | 8-12h | **74-108h** |
| **M6 (`+ HiveBox P6 -> Gate R4`)** | 14-20h | 22-30h | 18-26h | 8-12h | 7-10h | **69-98h** |
| **M7 (`Standalone Capstone -> Gate R5`)** | 6-10h | 12-16h | 24-38h | 8-12h | 8-12h | **58-88h** |
| **Total Focused Core Engineering** | **67-98h** | **105-148h** | **101-153h** | **42-63h** | **43-63h** | **358-525h** |

- **Calendar Translation Examples:**
  - Reaching `Gate R1` (~`92-137h` from today): ~`9-14 wks` at `10h/wk`, ~`5-8 wks` at `18h/wk`, ~`4-6 wks` at `25h/wk`.
  - Reaching `Gate R2` (~`157-231h` from today): ~`16-23 wks` at `10h/wk`, ~`9-13 wks` at `18h/wk`, ~`6-9 wks` at `25h/wk`.
  - **Market `Time-to-Offer`:** Expect an active search/interview feedback cycle (`1-4+ months` in parallel starting from `Gate R1-R2`), independent of lab hours.

---

## 5. Three-Market Global Career Mobility & Frequent Egypt Visit Policy

*(Open to working in Egypt, working globally remote from Egypt, **or relocating internationally anywhere worldwide** — subject to practical feasibility of **frequent family visits to Egypt** (`monthly` / `every-two-months` / `quarterly`, never assuming `1–4` visits/year suffices). Do NOT collapse these three markets into one mixed total.)*

<div className="sre-table-wrap">
  <table className="sre-table">
    <thead>
      <tr>
        <th>Market Track</th>
        <th>60-Day Live Snapshot (`2026-12-12`)</th>
        <th>Visa &amp; Work Arrangement</th>
        <th>Flight &amp; Frequent Egypt Visit Reality</th>
        <th>Compensation &amp; Net Trade-Off</th>
        <th>Verdict</th>
      </tr>
    </thead>
    <tbody>
      {THREE_MARKET_MOBILITY_MATRIX.map((row) => (
        <tr key={row.market}>
          <td><strong>{row.market}</strong><div className="sre-mini-meta">{row.roleSplit}</div></td>
          <td><code>{row.observed60dCount}</code></td>
          <td>{row.visaAndArrangement}</td>
          <td>{row.flightAndFrequentVisitReality}</td>
          <td>{row.compensationAndNetNotes}</td>
          <td><strong>{row.strategicVerdict}</strong></td>
        </tr>
      ))}
    </tbody>
  </table>
</div>

> **Evaluation Standard for International Relocation Offers:** Compare **(1) Visa & relocation support**, **(2) Net income after taxes & local housing**, **(3) Direct flight frequency, duration & round-trip cost to Cairo**, and **(4) Annual leave + remote-work-from-abroad days** before accepting any physical relocation.
