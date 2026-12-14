---
title: "Module 7: Capstone Project"
sidebar_label: "7. Capstone Project"
description: "Self-driven project to put everything together and create an industry-grade project which includes defining the requirements gathering, setting the plan, implementation, and review"
toc_max_heading_level: 2
tags:
  - Code
  - Containers
  - Continuous Delivery
  - Continuous Deployment
  - Continuous Integration
  - DevOps Methodology
  - Infrastructure
  - Observability
  - Operating System
  - Planning
  - Software Production
keywords:
  - Code
  - Containers
  - Continuous Delivery
  - Continuous Deployment
  - Continuous Integration
  - DevOps Methodology
  - Infrastructure
  - Observability
  - Operating System
  - Planning
  - Software Production
---

import ModuleHeader from '@site/src/components/ModuleHeader';
import {DepthBadge, SourceBadge, StatusBadge, TrackBadge} from '@site/src/components/SreDev/Badges';
import {ProgressSeparationDiagram} from '@site/src/components/SreDev/Diagrams';
import {
  ModuleGateSection,
  ModuleOverviewPanel,
  SectionAccordion,
  SupportingActivitiesDrawer,
} from '@site/src/components/Roadmap/ModuleExperience';

<ModuleHeader />

<p align="center">
  <img class="module-overview-image" alt="Module Overview" border="0" width="90%"
  src={require('./module-07-overview.png').default} />
</p>

## Module Overview {#module-overview}

<ModuleOverviewPanel
  moduleNum={7}
  focusAreasText="Requirements (20%), Planning (15%), Implementation (40%), Review (25%)"
  objectives={["Independently define requirements, plan architecture, implement, and review an end-to-end DevOps capstone.", "Apply GitOps and cumulative foundations across the full SDLC with pairing and final defense."]}
/>

:::warning
Unlike the [HiveBox project](../../projects/hivebox/) where pairing is recommended, this **capstone project cannot be done without pairing!** You should do it with someone more experienced than you.
:::

:::tip
This project should follow the same MVP approach and work in phases and always remember ... **Make it work, make it right, then make it fast!**
:::

<SectionAccordion sectionId="sec-7-1" anchorId="71-requirements" title="7.1 Requirements" defaultOpen={false}>

## 7.1 Requirements {#71-requirements}

- The goal of this phase is to gather the requirements for the project
- Brainstorm and find the project idea. It should be an end-to-end project and cover most of what you learned.
- Define the project scope and objectives.
- Identify functional and non-functional requirements.
- Define success metrics (KPIs).

</SectionAccordion>

<SectionAccordion sectionId="sec-7-2" anchorId="72-plan" title="7.2 Plan" defaultOpen={false}>

## 7.2 Plan {#72-plan}

- Decide which agile planning methodology that you will use.
- Create a high-level project roadmap.
- Identify the tech stack that will be used in the project.
- Define a reasonable timeline for the project.
- Make a simple risk assessment to spot the obstacles you know or don't know about.

</SectionAccordion>

<SectionAccordion sectionId="sec-7-3" anchorId="73-implementation" title="7.3 Implementation" defaultOpen={false}>

## 7.3 Implementation {#73-implementation}

- The goal of this phase is to implement the technical aspects of the project.
- The implementation should be fully documented so anyone can easily understand and run/reproduce it.
- It should cover all focus areas covered in the previous modules.
- It follows the GitOps approach as much as possible. No magic work should be done outside the project's Git repo!

</SectionAccordion>

<SectionAccordion sectionId="sec-7-4" anchorId="74-review" title="7.4 Review" defaultOpen={false}>

## 7.4 Review {#74-review}

- The goal of this phase is to review the project's outcome.
- Verify and validate each plan phase and match it with the implementation.
- Asset the whole project and what has been done compared to the original plan and goal.
- Conduct a final retrospective and identify future work.
- Write the takeaways of the project.

</SectionAccordion>

<ModuleGateSection
  kind="interview"
  gateId="interview-m7"
  anchorId="interview-questions"
  title="Interview Questions"
  subtitle="Review and practice all official interview questions after completing the Module Quiz."
>

## Interview Questions {#interview-questions}

Review the interview questions related to [Module 7](../../interview/common-questions#module-7).

</ModuleGateSection>

<ModuleGateSection
  kind="hivebox"
  gateId="hivebox-phase-7"
  anchorId="hands-on"
  title="Hands-on — HiveBox Phase 7 & Capstone"
  subtitle="Explicit confirmation with complete Capstone & HiveBox Phase 7 evidence is required."
>

## Hands-on — HiveBox Phase 7 & Capstone {#hands-on}

Follow the [HiveBox project phase 7](../../projects/hivebox#phase-7) guide to bridge into your standalone Capstone.

</ModuleGateSection>

<SupportingActivitiesDrawer moduleNum={7} title="Module 7 Supporting SRE Dev Activities & Extensions">

## SRE Dev Track — Graduation Capstone Specification (`Standalone Platform Gate R5`) {#sre-dev-m7}

<p><SourceBadge type="extension" /> <StatusBadge status="Not Started" /></p>

> **Prerequisites & Hard Architectural Rule:** **Prerequisites:** `Module 6 + HiveBox Phases 1–6 + Evidence Gate R4 closure.` Official Module 7 stays verbatim above as **`Track A (Original Roadmap)`**. Unlike `HiveBox` (Phases 1–6), this **`Track B (SRE Dev Extension)`** Graduation Capstone **MUST be built in a dedicated standalone repository** (`NOT` inside `Hivebox`) and proves independent engineering mastery (`L5 Advanced -> L6 Architecture` entry) before unlocking **Post-M7 AI Infrastructure Specialization (`Stages A-D`)**.

<ProgressSeparationDiagram />

### 1. Mandatory Capstone Deliverables (`All 11 Required to Pass Gate R5`)

| # | Deliverable Area | Required Implementation & Depth | Pass / Fail Acceptance Criterion |
| --- | --- | --- | --- |
| **1** | **Architecture & Design Diagrams** | Full system context, network topology (`VPC/Ingress/Namespace/Storage`), request/telemetry paths, and explicit failure domains (`L5–L6`). | Must trace packet, auth, cache, and alert flows clearly with zero ungrounded buzzword boxes. |
| **2** | **Architecture Decision Records (`3–5 ADRs`)** | Documented `Context -> Options Considered -> Chosen Decision -> Trade-offs & Known Risks` covering runtime, IaC, database/state, GitOps, and cost. | Rejected alternatives must state concrete engineering reasons (not "industry standard"). |
| **3** | **Infrastructure as Code (`Terraform` + `KMS`)** | Modular `Terraform` provisioning cloud VPC, IAM OIDC roles, KMS-encrypted remote backend + lock, and `Plan-in-PR` CI workflow. | Clean `plan`, `apply`, and verified **non-destructive + teardown** proof with `0` orphan cost traps. |
| **4** | **Kubernetes Platform Deployment** | Reproducible cluster (`Kind` + Cloud target), `Helm`/`Kustomize` overlays, `requests/limits`, `liveness/readiness` probes, and `SIGTERM` graceful shutdown. | Zero default/root workloads; pods recover deterministically across restarts. |
| **5** | **CI/CD, Pull GitOps & Lightweight Golden Path (`Argo CD`)** | CI tests + caching + build once + OCI promotion; `Argo CD` declarative sync across dev/staging/prod + **1 reusable Golden Path CI/Kustomize starter template** (no heavy Backstage portal). | Manual cluster edits detected & reconciled declaratively by `Argo CD`; new service scaffolds cleanly from template. |
| **6** | **Security & Supply-Chain Controls** | Separated `gitleaks`, `Trivy fs/image/config`, `SBOM`, `Cosign` signature verification, `Kyverno` admission policies, and default-deny `NetworkPolicy`. | Deliberate secret commit, unpinned/unsigned or root pod, and unsafe network egress **fail automatically**. |
| **7** | **Observability & SLO Governance** | Golden Signals + `Prometheus + Grafana`, structured `Loki` logs (`trace_id`), `OpenTelemetry` awareness, explicit **`SLIs/SLOs/Error Budget`**, and symptom alerts. | Alert fires cleanly under injected `5xx`/latency degradation and links directly to runbook. |
| **8** | **Failure Injection & Troubleshooting** | Controlled fault experiments (dependency outage, bad deploy/probe failure, pod crash, config drift) + written RCA walk-throughs. | Root cause isolated via telemetry (`logs/metrics/events`) and fixed cleanly via Git PR. |
| **9** | **Backup & Disaster Recovery (`RTO/RPO`)** | Automated state backup + live timed restore drill into clean environment verifying data checksums & service readiness. | Measured **`RTO` and `RPO`** recorded honestly against target SLA + verified recovery log. |
| **10** | **Performance & Cost Analysis (`k6 + FinOps`)** | Reproducible `k6` load-to-saturation profile (`p50/p95/p99` + RPS) paired with `AWS Budget Alert` + **Monthly FinOps Cost Sheet**. | Shows quantified resource right-sizing impact (`requests/limits`) + monthly cost drivers. |
| **11** | **Technical Presentation & Runbooks** | Crisp reproducible `README.md`, **3+ Operational Runbooks**, and a 15-minute live/recorded architecture defense defending trade-offs & incident handling. | Reviewer can reproduce environment cleanly and challenge any failure or cost assumption. |

### 2. Capstone Scope & Employability Outcome (`Gate R5`)
* **Tracks Unlocked (`Gate R5`):** Full readiness for **`Platform Engineer`** and **`Infrastructure Engineer`** (`-> Unlock to Senior Platform / AI Platform`) interviews across Egypt (`Market 1`), Worldwide Remote (`Market 2`), and Relocation (`Market 3`), with **ATS `CV v3.0`**.
* **Explicit Gate Boundary:** Only **after passing Gate R5** does the formal **[Post-M7 AI Infrastructure Specialization](/sre-dev/ai-infrastructure)** (`vLLM`, `CUDA/MIG`, `DCGM`, `RDMA`, `LiteLLM`) unlock.
* Cross-check against the **[9-Area Top-Tier Competency Map](/sre-dev/platform-and-sre)** and **[Cloud Security & FinOps Matrix](/sre-dev/cloud-security-finops)**.

</SupportingActivitiesDrawer>
