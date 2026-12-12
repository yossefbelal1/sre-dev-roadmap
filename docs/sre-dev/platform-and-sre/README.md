---
title: "Platform Engineering & SRE Evolution Map"
sidebar_label: "Platform & SRE Map"
sidebar_position: 5
description: "Platform-first, SRE-informed progression locked behind Module 7 with strict 4-tier tool depth controls to prevent tool bloat."
toc_max_heading_level: 3
---

import {SkillDistributionMatrix} from '@site/src/components/SreDev/SkillDistributionMatrix';
import {CompetencyAndDepthMap} from '@site/src/components/SreDev/CompetencyAndDepthMap';
import {ProgressSeparationDiagram} from '@site/src/components/SreDev/Diagrams';

> **Career Sequence Directive:** `Core Engineering (Modules 1-7) -> Employability (Evidence Gates) -> Platform Engineering -> Advanced SRE / Platform Capabilities -> AI Platform Engineering -> AI Infrastructure Architecture`

---

## 1. Strictly Locked Sequence & Anti-Bloat Rules

<ProgressSeparationDiagram />

### Tool Depth Governance (Preventing Tool Sprawl)
We never turn every tool mentioned in job ads into a mandatory lab. Every platform, SRE, and AI capability is classified strictly across four depths:
- **Hands-on (`Required Proof`):** **One chosen high-leverage tool per architectural slot** (`Terraform` for IaC, `Argo CD` for GitOps, `Helm + Kustomize` for packaging, `Kyverno` for K8s policy, `Prometheus + Grafana + Loki` for observability, `gitleaks + Trivy` for CI gates).
- **Understand:** The core mechanism, packet/failure path, or security boundary.
- **Awareness Only (`No Mandatory Lab`):** Know why technologies like **`Backstage / Port`**, **`Crossplane`**, **`Karpenter`**, **`OpenTofu`**, **`Pulumi`**, and **`Floci`** exist and their trade-offs — without blocking core progress to set up five overlapping portals or IaC engines.
- **Deferred (`Post-M7 Only`):** Reserved for post-Capstone specialization (`vLLM`, `GPU Operator`, `DCGM`, `RDMA/InfiniBand`).

---

## 2. Three-Layer Platform Engineering Progression

| Platform Dimension | Layer 1: Employability Core (`M3-M6`) | Layer 2: Platform Engineer (`M6-M7 & Post-Core`) | Layer 3: Senior Platform / Scale |
| --- | --- | --- | --- |
| **IaC & Packaging** | `Terraform` Modules + Remote State + `Plan-in-PR`, `Helm` + `Kustomize` (`Hands-on`) | Reusable Internal Module Catalog & Golden Path CI/CD Templates (`Hands-on`) | Multi-env / Org-scale Drift Governance, `OpenTofu`/`Pulumi` (`Awareness -> Role-driven`) |
| **GitOps & Guardrails** | `Argo CD` Pull GitOps + `Trivy config` (`Hands-on`) | **`Kyverno`** Policy-as-Code + Soft Multi-Tenancy (`Namespace/RBAC/Quota/NetworkPolicy`) (`Hands-on`) | `Cosign` admission verification, `Argo Rollouts` Canary, Custom Operators (`Awareness`) |
| **Secrets & Identity** | No plaintext secrets in Git; K8s Secrets / `.env` hygiene (`Hands-on`) | Workload Identity & `External Secrets Operator` pattern (`Understand / M5-6`) | Dynamic short-lived PKI/DB secrets (`Vault` scale) (`Deferred / Role-driven`) |
| **DevEx, IDP & Self-Service** | Reproducible local + CI checks (`Ruff`, `Kind`), readable READMEs & ADRs (`Hands-on`) | Product mindset (`DORA` clarity, self-service GitOps templates) (`Understand -> M7`) | **`Backstage / Port` IDP** & **`Crossplane`** Compositions (`Awareness in Core -> Depth Later`) |
| **FinOps** | Cost-Aware Lab Checklist (`AWS Budget Alerts + Safe Teardown`) (`Hands-on M4-5`) | K8s `requests/limits` right-sizing & cost attribution awareness (`Hands-on M6`) | Automated `OpenCost`/`Kubecost` chargeback & `Karpenter` spot fleets (`Awareness -> Scale`) |

---

## 3. SRE Capabilities Progressive Integration (Zero Early M2 Stuffing)

| Stage | Integrated SRE Capabilities | Why Timed Here |
| --- | --- | --- |
| **M2 (`Track B`)** | **8 Linux/Network RCA drills**, timeouts, exit codes, log signals | Operational troubleshooting starts with hosts, ports, DNS, and logs before distributed terms. |
| **M3 (`Track B`)** | Upstream failure mocking (`5xx/timeout/stale`), `Configurable Freshness`, `ADR #1-2` | Code reliability must hold before deploying to orchestrators. |
| **M4 (`Track A+B`)** | **`Prometheus + Grafana`**, **Golden Signals (`Latency/Traffic/Errors/Saturation`)**, initial `/metrics` **`SLI`**, Kubernetes Probes & Graceful Shutdown | Introduces live metrics telemetry precisely when the first containerized service runs on K8s. |
| **M5 (`Track A+B`)** | Centralized Logs (`Grafana Alloy + Loki`), **`trace_id` correlation**, dependency-aware `/readyz` (`Valkey + S3`), Integration & Failure Testing | Distributed dependencies require tracing failures across cache/store boundaries. |
| **M6 (`Track B`)** | **`SLIs / SLOs / Error Budgets`**, Symptom/Burn-Rate Alerting, **Incident Lifecycle**, **Blameless Postmortems**, **`k6` Performance Baseline**, Capacity reasoning, **DR Backup/Restore Drill (`RPO/RTO`)** | Full production-grade SRE closes missing reliability engineering inside original M6 without delaying earlier modules. |
| **M7 (`Gate R5`)** | Complete SRE Defense Rubric (`SLO spec + 3 Runbooks + DR Drill + Postmortem + Cost Sheet`) | Formal practical anchor unlocking Post-M7 specializations. |

---

## 4. Filterable Engineering Skill Distribution (`v3` Master Catalog)

<SkillDistributionMatrix />

---

## 5. Top-Tier 9-Area Competency Map, Six-Level Depth (`L1–L6`) & Career Differentiation {#top-tier-competencies}

<CompetencyAndDepthMap />
