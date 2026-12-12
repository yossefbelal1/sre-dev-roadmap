# ChatGPT Direct Progress & Deploy Integration

This setup allows **ChatGPT (Custom GPT with Actions)** to read `static/data/progress.json`, dispatch validated milestone updates to GitHub Actions, rebuild the Docusaurus dashboard, and redeploy `https://yossefbelal1.github.io/sre-dev-roadmap/` automatically from chat — **without manual file edits or commits**.

---

## Security & Privacy Rules (Mandatory)
1. **Never paste any token into chat messages, repository files, or OpenAPI YAML.** Store the token exclusively inside ChatGPT's encrypted **Action Authentication -> API Key -> Auth Type: Bearer** field.
2. **Generate a fresh Fine-Grained PAT** restricted ONLY to repository `yossefbelal1/sre-dev-roadmap`:
   - Repository access: **Only select repositories** -> `yossefbelal1/sre-dev-roadmap`
   - Permissions:
     - **Actions:** `Read and write` (dispatches `update-progress.yml` and checks run status)
     - **Contents:** `Read-only` (reads `static/data/progress.json` via `getCurrentProgress`)
     - All other permissions: `No access`
   - Never reuse or share any previously exposed token.
3. **Dropbox Private Record Stays Private:** `Youssef-Kamel-DevOps-Master-Profile.md` stays exclusively on Dropbox/offline. Only sanitized public progress summaries (`item_id`, `status`, public `https://` evidence links, and technical notes) are dispatched.

---

## Custom GPT Setup in ChatGPT (Exact Steps)

### Action 1 — GitHub Controller (Required, Authenticated)
1. Open ChatGPT -> **Explore GPTs -> Create -> Configure**.
2. Click **Actions -> Create new action**.
3. Paste the full contents of [`openapi-github-progress.yaml`](./openapi-github-progress.yaml).
   - Provides all three operations on `https://api.github.com`:
     - `getCurrentProgress` (`GET /repos/yossefbelal1/sre-dev-roadmap/contents/static/data/progress.json`)
     - `dispatchProgressUpdate` (`POST /repos/yossefbelal1/sre-dev-roadmap/actions/workflows/update-progress.yml/dispatches`)
     - `listRecentWorkflowRuns` (`GET /repos/yossefbelal1/sre-dev-roadmap/actions/workflows/update-progress.yml/runs`)
4. Under **Authentication**:
   - **Authentication Type:** `API Key`
   - **Auth Type:** `Bearer`
   - **API Key:** Paste your single-repo Fine-Grained PAT inside ChatGPT's secure field only, then click **Save**.
5. Set **Privacy policy URL** to: `https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev/deployment-automation/`.

### Action 2 — Live Public Reader (Optional, No Auth)
If you want ChatGPT to read raw decoded JSON without decoding GitHub's Base64 `content` field:
1. Click **Create new action** -> paste [`openapi-public-progress.yaml`](./openapi-public-progress.yaml).
2. Leave **Authentication** set to `None`.
   - Provides `getLivePublicProgress` (`GET https://yossefbelal1.github.io/sre-dev-roadmap/data/progress.json`).

### System Instructions (Paste into GPT **Instructions**)
```text
You are the SRE Dev Roadmap Progress Assistant for yossefbelal1/sre-dev-roadmap.
Before dispatching any progress update:
1. Read current progress using getLivePublicProgress (if configured) or getCurrentProgress (note: GitHub Contents API returns Base64-encoded JSON in `content`; check valid `item_id` values carefully).
2. Enforce strict engineering integrity and privacy rules:
   - Never mark any item `Completed` unless the user explicitly confirms completion AND supplies a verified public `https://` `evidence_url` proving Execute + Explain + Troubleshoot.
   - Never skip directly from `Not Started -> Completed` or `Blocked -> Completed`; transition through `In Progress` or `Needs Review` first.
   - Never include tokens, emails, local OS paths, Master Profile filenames, or personal/financial/health/family details in `notes`.
3. For dry-run testing, call dispatchProgressUpdate with `ref: "main"` and `dry_run: true`. For approved updates, confirm inputs with the user first and send `dry_run: false`.
4. After dispatch returns 204, call listRecentWorkflowRuns to confirm the latest `Update Learning Progress & Redeploy` run status/conclusion, and report the exact run link alongside https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev/.
```
