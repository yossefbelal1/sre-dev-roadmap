---
sidebar_label: AIOps
title: AIOps - Advanced
description: DevOps-like role in the artificial intelligence domain
sidebar_position: 8
toc_max_heading_level: 2
tags:
  - Advanced
  - AIOps
  - Growth
  - Job
  - Role
keywords:
  - Advanced
  - AIOps
  - Growth
  - Job
  - Role
---

import {SourceBadge, TrackBadge} from '@site/src/components/SreDev/Badges';

This section will cover how to be an AIOps and LLMOps Engineer.

:::info
**Work in progress.**
:::

---

## SRE Dev Extension — Monitoring-First AIOps & Agentic Ops Bridge {#sre-dev-aiops}

<p><SourceBadge type="extension" /> <TrackBadge track="Track B: SRE Dev Extension" /></p>

> **Dependency-First Prerequisite Rule (`Conceptual in Core -> Practical Post-M7`):** Never attempt AIOps without real **Monitoring first** (`Prometheus` M4 -> `Loki trace_id` + `OTel` concepts M5 -> `SLOs/Error Budgets` M6), and never build AI Agents before **LLM Fundamentals** (`M2 ext-2-5`) and deterministic **CI/CD Gates** (`M3`).

1. **Foundation (`M2 ext-2-5`):** LLM uncertainty, tokens, context window, and keeping secrets out of prompts.
2. **Code & CI Workflows (`M3 ext-3-1`):** AI Coding Agents constrained by deterministic `Ruff + pytest + gitleaks + Trivy`.
3. **Observability Prerequisite (`M4–M6`):** Golden Signals, `Loki` correlation IDs, `OpenTelemetry` span concepts, Error Budgets, and Incident Lifecycle.
4. **Monitoring-First AIOps & RAG Concepts (`M6 ext-6-1`):** Read-only `MCP` triage helpers & runbook RAG architecture (`Conceptual` only, human sign-off required).
5. **Post-M7 Production Inference (`Stages A–D`):** Self-hosted `vLLM`, `DCGM`, `LiteLLM` routing, and Token FinOps -> [AI Infrastructure Specialization](/sre-dev/ai-infrastructure).

