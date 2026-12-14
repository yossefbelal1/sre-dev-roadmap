---
title: "Deployment & Progress Automation"
sidebar_label: "Deployment & Automation"
sidebar_position: 9
description: "GitHub Pages hosting configuration, sanitized progress.json schema, least-privilege CI/CD workflows, and privacy guardrails."
toc_max_heading_level: 3
---

# GitHub Pages Deployment & Automated Progress System

This page documents the **GitHub Pages hosting architecture** and **automated progress tracking pipeline** built on top of the locked `P0–P2` curriculum baseline.

> **Deployment Honesty Gate:** Repository workflows and subpath configuration are verified locally; the public URL `https://yossefbelal1.github.io/sre-dev-roadmap/` becomes live only after pushing to GitHub and observing a green `.github/workflows/deploy.yml` run.

---

## 1. Subpath Configuration & Upstream Preservation

- **Docusaurus Config (`docusaurus.config.ts`):**
  - `url`: `https://yossefbelal1.github.io`
  - `baseUrl`: `/sre-dev-roadmap/`
  - `organizationName`: `yossefbelal1`
  - `projectName`: `sre-dev-roadmap`
  - `trailingSlash`: `true` (preserves relative upstream documentation links such as `../../projects/hivebox` without stripping `/sre-dev-roadmap/`)
- **Subpath-Safe Asset & Route Handling:**
  - `src/theme/MDXComponents.tsx` automatically prefixes `/img/` and `/research/` references with Docusaurus `baseUrl` without modifying upstream Markdown files.
  - `src/theme/DocItem/Content/index.tsx` matches `/projects/hivebox` with or without `/sre-dev-roadmap/`.
  - Footer attribution and `CC BY-SA 4.0` notice for [DevOpsHiveHQ/dynamic-devops-roadmap](https://github.com/DevOpsHiveHQ/dynamic-devops-roadmap) remain preserved verbatim.

---

## 2. Sanitized Progress Schema (`progress.json`)

Public progress lives in [`static/data/progress.json`](pathname:///sre-dev-roadmap/data/progress.json) and conforms to `schemas/progress.schema.json`:

| Capability | Design Guarantee |
| --- | --- |
| **Eight Learning Statuses** | `Not Started`, `In Progress`, `Studied`, `Quiz Completed`, `Reviewed`, `Completed`, `Needs Review`, `Blocked` |
| **Scope Separation** | Explicit `experience_scope` (`learning`, `practical_implementation`, `operational_experience`) plus Track A/Track B classification |
| **Track A / Track B Gate Separation** | `official_sections`, `official_practical_labs`, quiz, interview, and HiveBox phase control Original Roadmap closure; `extension_sections` and `extension_labs` are validated but do not block Track A module completion. Gate `R0` handles additional Track B evidence. |
| **Tracked Milestones** | Modules `1–7`, granular Module 2 topics/labs, `HiveBox Phases 1–7`, standalone `Module 7 Capstone`, and Career Gates `R0–R5` |
| **Append-Only Audit Log** | `history[]` records `entry_id`, UTC `timestamp`, `previous_status -> new_status`, `evidence_url`, `source`, `actor`, and `workflow_run_id` |
| **No Premature Completions** | Infrastructure rollout (`P0–P2` + Pages automation) adds zero unearned module closures |

---

## 3. GitHub Actions Workflows (`GITHUB_TOKEN` Least Privilege)

### A. Static Site Deployment (`.github/workflows/deploy.yml`)
- **Triggers:** `push` to `main` and `workflow_dispatch`.
- **Permissions:** `contents: read`, `pages: write`, `id-token: write`.
- **Pipeline:**
  1. `python scripts/privacy_guard.py` (blocks private profile files, tokens, secrets, local user paths).
  2. `python scripts/update_progress.py --validate-only` (verifies JSON schema, URL formats, completion rules, and history invariants).
  3. `npm ci && npm run build` (runs production bundling and Docusaurus `onBrokenLinks: 'throw'` check).
  4. `actions/configure-pages@v5` -> `actions/upload-pages-artifact@v3` -> `actions/deploy-pages@v4`.

### B. Automated Progress Update (`.github/workflows/update-progress.yml`)
- **Trigger:** Manual or API `workflow_dispatch` accepting `item_id`, `status`, `evidence_url`, `notes`, `confirm_completed`, and `dry_run`.
- **ChatGPT Remote MCP Integration (`integrations/mcp/`):** Because OpenAI replaced legacy Custom GPT Actions with **ChatGPT Plugins & Custom MCP Servers**, the repository ships an OAuth 2.1 + PKCE Streamable HTTP MCP gateway (`integrations/mcp/server.py`, containerized via `integrations/mcp/Dockerfile` and `render.yaml`) exposing `get_current_progress`, `update_progress`, and `get_workflow_status`. Deployment and OAuth setup steps live in [`docs/remote-mcp-deployment.md`](https://github.com/yossefbelal1/sre-dev-roadmap/blob/main/docs/remote-mcp-deployment.md).
- **Legacy OpenAPI Reference (`integrations/chatgpt/`):** Retained in the repository as REST API documentation (`openapi-github-progress.yaml` & `openapi-public-progress.yaml`) for direct GitHub API automation outside ChatGPT.
- **Permissions:** `contents: write`, `pages: write`, `id-token: write` via ephemeral `GITHUB_TOKEN` (no PAT required).
- **Safe Input Binding:** All `workflow_dispatch` inputs pass through environment variables rather than raw shell interpolation.
- **Validation Gates Before Commit:**
  - Rejects unknown `item_id`.
  - Rejects `Not Started -> Completed` and `Blocked -> Completed` direct jumps.
  - Rejects `Completed` unless `confirm_completed=true` and a valid non-loopback `https://` `evidence_url` is provided.
  - Rejects duplicate no-op transitions.
  - Rejects private profile references, emails, local paths, tokens, or personal/financial/health/family keywords.
  - Runs full `npm run build` **before** pushing `static/data/progress.json` back to `main`, then deploys updated artifacts directly to GitHub Pages.

---

## 4. Critical Privacy Controls

- **Dropbox Private Record Stays Private:** `Youssef-Kamel-DevOps-Master-Profile.md` is git-ignored in `.gitignore`, checked by `scripts/privacy_guard.py`, and must never be committed to any public branch or release ZIP.
- **Zero Secrets in Code or Workflow Dispatch:** No tokens, credentials, local OS paths, financial details, health details, or family constraints are stored in `static/data/progress.json` or GitHub Actions logs.

Full repository push commands are listed in `DEPLOYMENT.md` at the repository root.
