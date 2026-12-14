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
  FOUNDATIONAL_GAPS_MATRIX,
  GOVERNING_STANDARD,
  OUT_OF_SCOPE_FOR_FOUNDATION,
  PREREQUISITE_SEQUENCE_RULES,
  ROADMAP_2027_GAP_MATRIX,
} from '@site/src/data/sreDevData';
import {DependencySequenceDiagram} from '@site/src/components/SreDev/Diagrams';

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

---

## 4. Explicit Out-of-Scope Boundaries for Core Foundation (Module 2)

Do **not** treat any of the following as blockers or prerequisites for closing Module 2 or applying for entry-level DevOps roles:

<ul>
  {OUT_OF_SCOPE_FOR_FOUNDATION.map((item) => (
    <li key={item}>{item}</li>
  ))}
</ul>

---

## 5. Dependency-First 2027 Sequence & Sizing Rules {#dependency-sequence}

Every new capability is classified strictly across **`Essential Practical`**, **`Conceptual`**, **`Advanced Awareness`**, or **`Post-Roadmap`** so Module 2 stays lean and Core Modules `1–7` remain achievable in **5–8 months**:

<DependencySequenceDiagram />

<div className="sre-table-wrap">
  <table className="sre-table">
    <thead>
      <tr>
        <th>Dependency Rule</th>
        <th>Sizing Tier</th>
        <th>Learn First (Prerequisite)</th>
        <th>Then Unlock</th>
        <th>Why Order Matters</th>
        <th>Placement</th>
      </tr>
    </thead>
    <tbody>
      {PREREQUISITE_SEQUENCE_RULES.map((row) => (
        <tr key={row.rule}>
          <td><strong>{row.rule}</strong></td>
          <td><code>{row.tier}</code></td>
          <td>{row.learnFirst}</td>
          <td>{row.thenUnlock}</td>
          <td>{row.whyOrderMatters}</td>
          <td><code>{row.mappedStages}</code></td>
        </tr>
      ))}
    </tbody>
  </table>
</div>

### 9-Domain Competency Verification Matrix (`Objectives -> Assessment`)

<div className="sre-table-wrap">
  <table className="sre-table">
    <thead>
      <tr>
        <th>Domain</th>
        <th>Tier</th>
        <th>Placement &amp; Prerequisites</th>
        <th>Learning Objective</th>
        <th>Practical Work / Artifact</th>
        <th>Assessment Criterion</th>
      </tr>
    </thead>
    <tbody>
      {ROADMAP_2027_GAP_MATRIX.map((row) => (
        <tr key={row.domain}>
          <td><strong>{row.domain}</strong></td>
          <td><code>{row.tier}</code></td>
          <td><code>{row.placement}</code><br /><small>Prereq: {row.prerequisites}</small></td>
          <td>{row.learningObjective}</td>
          <td>{row.practicalOrArtifact}</td>
          <td>{row.assessmentCriterion}</td>
        </tr>
      ))}
    </tbody>
  </table>
</div>

### Staged Foundational Bridges Summary

<div className="sre-table-wrap">
  <table className="sre-table">
    <thead>
      <tr>
        <th>Foundational Bridge</th>
        <th>Roadmap Placement</th>
        <th>Target Depth &amp; Verification</th>
      </tr>
    </thead>
    <tbody>
      {FOUNDATIONAL_GAPS_MATRIX.map((gap) => (
        <tr key={gap.foundation}>
          <td><strong>{gap.foundation}</strong></td>
          <td><code>{gap.placement}</code></td>
          <td>{gap.depth}</td>
        </tr>
      ))}
    </tbody>
  </table>
</div>
