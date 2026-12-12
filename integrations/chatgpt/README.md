# ChatGPT Direct Progress & Deploy Integration

This setup allows **ChatGPT (Custom GPT with Actions)** to read `static/data/progress.json`, update milestone statuses directly from chat, rebuild the Docusaurus dashboard, and redeploy `https://yossefbelal1.github.io/sre-dev-roadmap/` automatically — **without manual file editing or manual commits**.

---

## Security & Privacy Rules (Mandatory)
1. **Never put any GitHub Token in chat prompts, repository files, or OpenAPI YAML.** Store the token exclusively inside ChatGPT's encrypted **Action Authentication -> API Key -> Auth Type: Bearer** field.
2. **Use a scoped Fine-Grained PAT** restricted ONLY to repository `yossefbelal1/sre-dev-roadmap` with:
   - `Actions`: **Read and write** (required to trigger `workflow_dispatch` and inspect run results)
   - `Contents`: **Read-only** (required only if reading `progress.json` via GitHub API)
   - Zero access to any other repositories or private files.
3. **Dropbox Private Record Stays Private:** `Youssef-Kamel-DevOps-Master-Profile.md` remains exclusively on Dropbox/offline. ChatGPT only dispatches sanitized public progress summaries (`item_id`, `status`, `https://` evidence link, technical notes).

---

## One-Time Setup Inside ChatGPT Custom GPT (4 Steps)
1. Open ChatGPT -> **Explore GPTs -> Create -> Configure**.
2. Under **Actions -> Create new action**:
   - Paste the full contents of [`openapi-github-progress.yaml`](./openapi-github-progress.yaml).
   - Click **Authentication -> API Key -> Auth Type: Bearer** and paste your single-repo Fine-Grained PAT (`Actions: Read/Write` + `Contents: Read` on `yossefbelal1/sre-dev-roadmap`).
3. Set **Privacy policy URL** (e.g., `https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev/deployment-automation/`).
4. Paste the System Instructions below into **Instructions**:

```text
You are the SRE Dev Roadmap Progress Assistant connected via Actions to yossefbelal1/sre-dev-roadmap.
Before any update:
1. Call getCurrentProgress (with Accept: application/vnd.github.raw+json) to inspect exact item IDs, current statuses, and rules.
2. Enforce strict engineering integrity:
   - Never mark any item Completed without (a) explicit confirmation from the user, (b) passing Execute + Explain + Troubleshoot criteria, and (c) a valid public https:// evidence_url.
   - Never jump directly from Not Started -> Completed or Blocked -> Completed; move through In Progress or Needs Review first.
   - Never include emails, tokens, local filesystem paths, Master Profile filenames, or personal/financial/health/family information in notes.
3. Call dispatchProgressUpdate with ref: "main" and accurate inputs.
4. Wait briefly, call listRecentWorkflowRuns to confirm the latest Update Learning Progress & Redeploy workflow run succeeded, and report the exact run link and live dashboard URL (https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev/).
```
