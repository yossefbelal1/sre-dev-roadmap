---
sidebar_label: MLOps
title: MLOps - Advanced
description: DevOps-like role in the machine learning domain
sidebar_position: 7
toc_max_heading_level: 2
tags:
  - Advanced
  - Growth
  - Job
  - MLOps
  - Role
keywords:
  - Advanced
  - Growth
  - Job
  - MLOps
  - Role
---

import {SourceBadge, TrackBadge} from '@site/src/components/SreDev/Badges';

This section will cover how to be an MLOps Engineer.

:::info
**Work in progress.**
:::

---

## Useful Resources

- [Awesome MLOps](https://ml-ops.org/): A curated list of Machine Learning Operations resources ([repo](https://github.com/visenger/awesome-mlops)).

---

## SRE Dev Extension — CI/CD Before MLOps Bridge {#sre-dev-mlops}

<p><SourceBadge type="extension" /> <TrackBadge track="Track B: SRE Dev Extension" /></p>

> **Dependency-First Prerequisite Rule:** Master **CI/CD (`M3–M5`)** before **MLOps (`M6 Conceptual -> Post-M7 Practical`)**. MLOps extends deterministic software CI/CD into data versioning, reproducible evaluation gates, model registries, and inference drift monitoring.

| Stage | Prerequisite Core | What Extends into MLOps | Roadmap Placement |
| --- | --- | --- | --- |
| **1. Software CI/CD Core** | `pytest`, CI caching, `gitleaks/Trivy`, OCI images | Automated code/test checks & immutable artifacts | `Module 3` |
| **2. Data & Telemetry** | `PostgreSQL/S3`, `Prometheus`, `Loki + OTel` | Dataset/artifact storage & latency/error monitoring | `Modules 4–5` |
| **3. MLOps Concept** | CI/CD + `Argo CD` GitOps | Data + Code + Model versioning, offline eval gates, drift alerts (`Conceptual`) | `Module 6` (`ext-6-1`) |
| **4. Production AI Serving** | `Gate R5` + K8s + GPU Systems | `vLLM` / `Triton` / `KServe`, `MIG`, `DCGM`, Token FinOps (`Post-Roadmap`) | [Post-M7 AI Infra](/sre-dev/ai-infrastructure) |
