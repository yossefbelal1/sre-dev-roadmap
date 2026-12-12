# GitHub Pages Deployment & Automated Progress Tracking Guide

This repository hosts the **SRE Dev Roadmap** extension of the [Dynamic DevOps Roadmap](https://github.com/DevOpsHiveHQ/dynamic-devops-roadmap) (licensed under **CC BY-SA 4.0**) for GitHub Pages under:

- **GitHub Account:** `yossefbelal1`
- **Suggested Public Repository:** `sre-dev-roadmap`
- **Target GitHub Pages URL:** `https://yossefbelal1.github.io/sre-dev-roadmap/`

> **Attribution & Scope:** All original upstream modules (`Modules 1–7`), HiveBox instructions, quizzes, and CC BY-SA 4.0 attribution remain preserved. Nothing modifies the upstream `DevOpsHiveHQ/dynamic-devops-roadmap` repository.

---

## 1. Repository Setup Steps (One-Time)

1. Create a **public** repository named `sre-dev-roadmap` under `https://github.com/yossefbelal1`.
2. Verify privacy before the first push:
   ```bash
   python scripts/privacy_guard.py
   python scripts/update_progress.py --validate-only
   ```
   Ensure `Youssef-Kamel-DevOps-Master-Profile.md`, `.env*`, tokens, and any ZIP archives are excluded (already enforced in `.gitignore` and `privacy_guard.py`).
3. Configure your Git remote and push `main`:
   ```bash
   git remote add origin https://github.com/yossefbelal1/sre-dev-roadmap.git
   git checkout -b main
   git push -u origin main
   ```
4. Enable **GitHub Pages** in Repository **Settings -> Pages -> Build and deployment**:
   - Set **Source** to **`GitHub Actions`**.
   - In **Settings -> Actions -> General -> Workflow permissions**, allow Actions workflows to use default `GITHUB_TOKEN` (no PAT required).
5. Verify the first `.github/workflows/deploy.yml` run finishes green (`validate_and_build` + `deploy`) before treating the public URL as live.

---

## 2. Automated Learning Progress Updates (`workflow_dispatch`)

Do **not** manually hand-edit `static/data/progress.json` without running validation. Use the **`Update Learning Progress & Redeploy`** GitHub Actions workflow (`.github/workflows/update-progress.yml`):

1. Open **Actions -> Update Learning Progress & Redeploy -> Run workflow** on `main`.
2. Provide inputs:
   - `item_id`: Exact ID from `static/data/progress.json` (e.g., `module-01`, `module-02`, `hivebox-phase-3`, `gate-r0`).
   - `status`: One of `In Progress`, `Needs Review`, `Completed`, `Blocked`, `Not Started`.
   - `evidence_url`: Public `https://...` URL proving the milestone (mandatory when `status = Completed`).
   - `notes`: Sanitized engineering summary (private personal/financial/health/family terms, emails, tokens, and local paths are rejected).
   - `confirm_completed`: Must be checked (`true`) only when intentionally closing a milestone as `Completed`.
3. The workflow runs `scripts/update_progress.py`, re-runs `scripts/privacy_guard.py`, executes `npm run build`, commits `static/data/progress.json`, and deploys the rebuilt static site via `GITHUB_TOKEN` without needing a Personal Access Token.

### Enforced Governance Rules
- Direct transition `Not Started -> Completed` or `Blocked -> Completed` is rejected.
- `Completed` without `confirm_completed=true` and a valid `https://` `evidence_url` is rejected.
- Unknown IDs and duplicate no-op updates are rejected.
- Historical records in `history[]` are strictly append-only.
- Private Dropbox Master Profile stays offline/private and is never uploaded.
