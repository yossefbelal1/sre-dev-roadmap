---
title: Foundations
sidebar_position: 3
description: The foundations of the DevOps
image: /img/dynamic-devops-roadmap-modules.png
---

import DocCardList from '@theme/DocCardList';
import {FOUNDATIONAL_GAPS_MATRIX} from '@site/src/data/sreDevData';
import {SourceBadge} from '@site/src/components/SreDev/Badges';

<p align="center">
  <img class="page-cover-image" title="Dynamic DevOps Roadmap" alt="Dynamic DevOps Roadmap Modules" border="0" src="/img/dynamic-devops-roadmap-modules.png" />
</p>

Build a strong foundation for your DevOps career in an iterative and progressive manner.

<DocCardList />

---

## <SourceBadge type="extension" /> Early Foundational Gaps Placement Matrix

These engineering essentials are integrated into their proper core modules rather than split into oversized standalone detours (see [SRE Dev Dashboard](/sre-dev) for current status):

| Foundation Gap | Module Placement | Expected Operational Depth |
| --- | --- | --- |
| HTTP, DNS, TCP/IP request path | Module 1 recap / [Module 2](./module-02#sre-dev-api) | Explain and troubleshoot basic client-to-server flows |
| JSON & REST APIs | [Module 2](./module-02#sre-dev-api) | Parse, call APIs, validate payloads, handle failures |
| Python functions, modules, exceptions, libraries | [Module 2](./module-02#sre-dev-python) | Safe operational scripts with `requests`, `os`, `subprocess`, `json` |
| Linux processes/services/signals/permissions & RCA | [Module 2](./module-02#sre-dev-linux-rca) | Diagnose 8 core Linux & network failure scenarios on RHEL |
| Operational Security from Day 1 | [Module 2](./module-02#sre-dev-security) (deeper in 3, 5, 6) | Secrets hygiene, least privilege, verify AI shell commands |
| Container image/container lifecycle | [Module 2](./module-02) | Practical Docker CLI fluency |
| Testing, assertions & Lightweight ADRs | Module 2 bridge -> Module 3 | Test happy + failure paths; justify key choices |
| Cost-Aware Labs & FinOps basics | Intro in 2; Checklists in 4–6 | Track resources, teardown steps, budget alerts |
