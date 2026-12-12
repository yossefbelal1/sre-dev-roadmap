---
title: "AI-Era Engineering & Gate Strategy"
sidebar_label: "AI-Era Engineering"
sidebar_position: 6
description: "How AI-assisted coding, CI security gates (gitleaks vs Trivy), MCP diagnostics, and Post-M7 AI Infrastructure fit cleanly without hype or blind tool adoption."
toc_max_heading_level: 3
---

import {SkillDistributionMatrix} from '@site/src/components/SreDev/SkillDistributionMatrix';
import {CI_SECURITY_GATES} from '@site/src/data/sreDevData';

> **Rule:** Never make AI tools a substitute for foundational understanding, and **never** teach GPU cluster internals (`vLLM`, `CUDA`, `DCGM`, `RDMA`) before closing Core Engineering at **Module 7 (`Gate R5`)**.

---

## 1. Progressive Placement of AI-Era Engineering Skills

| Stage | AI Skill Category | Learning Depth | Strict Engineering Control |
| --- | --- | --- | --- |
| **M1-M2 (`P0`)** | AI Uncertainty (`Hallucination/Tokens`), Secrets out of prompts, Shell Command Audit | `Understand` | Review every AI command (`rm`, `chmod`, `sudo`, firewall) line-by-line; zero blind copy-paste before finishing M2 manual Python/Bash drills. |
| **M3 (`Track B`)** | AI-Assisted Test Edge Cases & Diff Drafting (`Copilot` / `Claude Code` class tools) | `Awareness -> Careful Use` | Allowed **above deterministic gates** only (`Ruff + pytest mocking + gitleaks + Trivy`). Engineer retains 100% authorship accountability. |
| **M4-M5 (`Track B`)** | AI-Assisted Kubernetes Event Triage & IaC Scaffolding Review | `Awareness` | Gather raw `kubectl describe/logs` or `terraform plan` + `Trivy config` evidence first; human verifies cost & IAM blast radius before `apply`. |
| **M6 (`Track B`)** | **Read-Only `MCP` (Model Context Protocol)** & AIOps Alert/Postmortem Drafting | `Awareness` | Starts only when real Logs, Metrics, Traces, SLOs, and GitOps state exist. Enforce **Read-Only tool scopes**, untrusted-input caution, and Human Sign-Off. |
| **Post-M7 (`Future Track`)** | **AI Infrastructure Specialization (`Stages A-D`)**: `vLLM`, `GPU Operator`, `DCGM`, `RDMA`, `AI Gateways/LiteLLM`, `Cost/1M Tokens` | `Deferred` | Formally unlocked ONLY after passing **Module 7 Capstone (`Gate R5`)**. |

---

## 2. Separated CI Security Gates (`gitleaks` vs. `Trivy`)

AI-assisted coding accelerates PR velocity — which increases the risk of leaked credentials, vulnerable libraries, or permissive Kubernetes YAML. Starting in **Module 3-4 (`Track B`)**, security scanning is explicitly split into independent pass/fail gates (avoiding vague "add scanning" instructions):

| Gate | Tool | Exact Scan Target | Pass / Fail CI Criterion |
| --- | --- | --- | --- |
| **1. Lint & Layer Hygiene** | `Ruff` + `Hadolint` | Python code (`app/`, `tests/`) & `Dockerfile` best practices (`non-root`, cache, layer pins) | Exit code `0` required pre-build (`Pylint` optional for upstream alignment) |
| **2. Secrets Detection** | **`gitleaks`** | **Git commit history**, PR diffs, tracked repo files for API keys, tokens, private keys | **Strict `Pass = 0` unapproved secrets**; any leak fails PR and mandates key rotation |
| **3. Dependency / FS CVEs** | **`Trivy` (`trivy fs`)** | `requirements.txt` / `pyproject.toml` and filesystem packages | Exit code `1` on fixable **`CRITICAL` CVEs** (`--ignore-unfixed` tracked cleanly; JSON/SARIF saved) |
| **4. Image Runtime CVEs** | **`Trivy` (`trivy image`)** | Built Docker image (OS base packages + installed Python deps) prior to `GHCR` push | Exit code `1` on fixable `CRITICAL` CVEs + verified `non-root` execution |
| **5. IaC & Manifest Misconfigs** | **`Trivy` (`trivy config`)** | `Dockerfile`, K8s manifests, Helm charts, Terraform HCL (`M4-M6`) | Fail PR on any `CRITICAL` or `HIGH` misconfiguration (`privileged`, missing limits, `0.0.0.0/0` exposure) |

---

## 3. AI-Era & Deferred AI Infrastructure Catalog

<SkillDistributionMatrix defaultDomain="AI-Era" />

> **Next Path Boundary (`P2` Live — Post-M7 Gate Applies):** Detailed deep-dive pages are now published at [AI Infrastructure Specialization (`/sre-dev/ai-infrastructure`)](/sre-dev/ai-infrastructure) (`Stages A-D`: `vLLM / Triton`, `NVIDIA GPU Operator / MIG / DCGM`, `RDMA / RoCEv2 / InfiniBand`, `AI Gateways & Token FinOps`) and [Cloud Security & FinOps Engineering (`/sre-dev/cloud-security-finops`)](/sre-dev/cloud-security-finops). Post-M7 GPU/inference tracks remain strictly locked behind **Module 7 (`Gate R5`)** so Core `M1-M7` momentum stays sharp.
