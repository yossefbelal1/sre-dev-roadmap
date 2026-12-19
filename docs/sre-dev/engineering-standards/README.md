---
title: "Engineering Standards & Learning System"
sidebar_label: "Engineering Standards"
sidebar_position: 3
description: "Capability maturity levels, activity vs. mastery rules, AI-assisted engineering workflow, and foundation scope boundaries."
toc_max_heading_level: 3
---

import {
  ENGINEERING_DEPTH_SCALE,
  ENGINEERING_PRINCIPLE,
  GOVERNING_STANDARD,
  OUT_OF_SCOPE_FOR_FOUNDATION,
} from '@site/src/data/sreDevData';

> **Governing Rule:** {GOVERNING_STANDARD}

## 1. Core Engineering Principle

<strong><code>{ENGINEERING_PRINCIPLE}</code></strong>

1. **Make it work:** Understand requirements, constraints, and acceptance criteria; build software/scripts that handle happy and failure paths cleanly.
2. **Make it right:** Review design, permissions, secrets hygiene, error handling, readability, and tests. Remove unnecessary complexity.
3. **Make it fast:** Measure latency, CPU, memory, and cloud cost first; optimize based on real telemetry rather than premature speculation.

---

## 2. Five Capability Levels vs. Learning Activity

Watching a video or asking AI to generate a script does **not** constitute `Completed` mastery. Progress status and technical capability are evaluated independently:

| Capability Level | Meaning | Minimum Proof Required |
| --- | --- | --- |
| **Understand** | Explain what the component does and why it exists | Concise explanation + failure awareness in your own words |
| **Implement** | Write, modify, or configure cleanly | Independent lab code or reviewed PR you can explain line-by-line |
| **Operate** | Run, observe logs, inspect processes/containers | Captured command outputs, health checks, exit codes |
| **Troubleshoot** | Isolate root cause from symptoms and verify fix | Documented symptom -> log/signal -> RCA -> verified resolution |
| **Optimize** | Improve cost, speed, or reliability safely | Before/after benchmark + ADR recording trade-offs |

### Six-Level Engineering Depth Scale (`L1–L6`) vs. Five Capability Levels

Use the Six-Level Engineering Depth Scale (`ENGINEERING_DEPTH_SCALE`) alongside the Five Capability Levels to distinguish conceptual familiarity from employability and staff-level architecture proof (full details in [Platform & SRE Map](/sre-dev/platform-and-sre#top-tier-competencies)):

<div className="sre-table-wrap">
  <table className="sre-table">
    <thead>
      <tr>
        <th>Depth Scale (<code>L1–L6</code>)</th>
        <th>Mapped Capability Level</th>
        <th>Operational Definition &amp; Proof Standard</th>
      </tr>
    </thead>
    <tbody>
      {ENGINEERING_DEPTH_SCALE.map((row) => {
        const capabilityMap = {
          L1: 'Understand',
          L2: 'Understand -> Implement (Guided)',
          L3: 'Implement',
          L4: 'Operate + Troubleshoot',
          L5: 'Optimize',
          L6: 'Optimize + System Architecture',
        };
        return (
          <tr key={row.code}>
            <td><strong>{row.label}</strong></td>
            <td><code>{capabilityMap[row.code]}</code></td>
            <td>{row.definition} <em>Proof:</em> {row.proofBar}</td>
          </tr>
        );
      })}
    </tbody>
  </table>
</div>

### Progress Status Definitions
- **Completed:** Acceptance criteria and independent capability proof met and verified.
- **In Progress:** Active study/lab implementation underway.
- **Needs Review:** Submitted/claimed work awaiting verification or formal resolution (e.g., HiveBox Phase 1 `fork: false`, Module 1 interview questions).
- **Not Started / Planned:** Queued for later roadmap stage; never mixed into current completion metrics.
- **Blocked:** Explicitly stopped by a missing prerequisite or unresolved defect.

### Learning Activity Scale (Does Not Equal Mastery)
`Watched` -> `Read` -> `Discussed` -> `Practised with Guidance` -> `Implemented Independently` -> `Tested` -> `Operated` -> `Troubleshot` -> `Demonstrated in a Project`.

---

## 3. AI-Assisted Engineering Workflow (Decision-Maker Model)

AI accelerates boilerplate, but the engineer retains 100% ownership of architecture, correctness, security, and operations:

1. Attempt problem decomposition and architecture sketch independently first.
2. Ask for conceptual hints or design options before requesting full implementation.
3. Understand inputs, flags, dependencies, and side effects before accepting generated output.
4. Use AI deliberately to accelerate repetitive scaffolding once requirements are clear.
5. Audit generated diffs, package choices, file permissions, and hardcoded secrets.
6. Test normal, missing, invalid, timeout, and failure inputs.
7. Inspect actual logs, exit codes, and regression behavior.
8. Justify key decisions using lightweight **Architecture Decision Records (ADRs)** from Module 3 onward.
9. Progress steadily through foundations without perfectionism traps.


## 4. Universal AI-Assisted Engineering Learning Loop (2026-12-19)

Apply this workflow across the official Dynamic DevOps Roadmap and SRE Dev extensions. AI accelerates implementation; it does not lower the required engineering understanding or waive any official learning outcome.

1. **Understand the problem:** Define the desired outcome, constraints, inputs, outputs, failure conditions, and acceptance criteria before requesting implementation.
2. **Design the solution:** Decompose responsibilities, trace the execution flow, identify dependencies and interfaces, and make important trade-offs explicit.
3. **Build with AI assistance:** Use AI for boilerplate, repetitive implementation, configuration, test scaffolding, and documentation when it improves efficiency.
4. **Review the result:** Inspect diffs, commands, dependencies, permissions, secrets handling, error paths, side effects, and maintainability. Never accept unexplained code or blind copy-paste.
5. **Test deliberately:** Verify expected behavior, invalid and missing inputs, dependency failures, timeouts, partial failures, regression behavior, and relevant security boundaries.
6. **Troubleshoot from evidence:** Use logs, exit codes, metrics, traces, and test output to isolate root cause; verify that the fix addresses the cause rather than hiding symptoms.
7. **Explain and own the outcome:** The learner must explain the implementation, risks, operational behavior, and key trade-offs in their own words and defend the decisions.

### Non-negotiable ownership and safety rules

- The learner remains accountable for correctness, security, reliability, maintainability, and production behavior, regardless of who or what generated the code.
- Manual typing volume is not a mastery metric. Evaluate understanding, review quality, test design, troubleshooting independence, and the ability to explain and operate the result.
- Foundational coding remains required. AI assistance does not replace Python, Bash, Linux, networking, Git, Docker, or the later infrastructure fundamentals.
- Treat generated code, shell commands, and infrastructure changes as untrusted until inspected and validated.
- Never place credentials, private keys, customer data, or other secrets in prompts or untrusted tools.
- Increase agent autonomy only when deterministic tests, least-privilege scopes, safe execution boundaries, and human approval are appropriate.

### Roadmap and assessment boundaries

- This workflow changes the teaching and implementation method only. It does not reorder Modules 1–7, remove official topics, waive quizzes/interviews/labs, or unlock future modules early.
- Supplementary AI-assisted work supports the official roadmap but does not silently replace its acceptance criteria.
- The learner's status remains whatever the latest verified progress ledger states; adopting this workflow is a process decision, not evidence of a new technical competency.
- Current application: Module 2 remains `In Progress`; the next learning step remains Section 2.1 Python Fundamentals assessment. Use code reading, debugging, test design, and practical verification to validate gaps. Do not repeat completed labs without a specific reason.

---

## 5. Explicit Out-of-Scope Boundaries for Core Foundation (Module 2)

Do **not** treat any of the following as blockers or prerequisites for closing Module 2 or applying for entry-level DevOps roles:

<ul>
  {OUT_OF_SCOPE_FOR_FOUNDATION.map((item) => (
    <li key={item}>{item}</li>
  ))}
</ul>
