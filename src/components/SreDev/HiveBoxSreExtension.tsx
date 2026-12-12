import React, { useEffect, useState } from 'react';
import Link from '@docusaurus/Link';
import { HIVEBOX_ENGINEERING_SPECS } from '../../data/sreDevData';
import { SourceBadge, StatusBadge } from './Badges';
import { HiveBoxLeanFlowDiagram } from './Diagrams';

export const HiveBoxSreExtension: React.FC = () => {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  // Defer mounting until post-hydration so zero extra DOM nodes touch upstream HiveBox hydration offsets.
  if (!mounted) {
    return null;
  }

  return (
    <section id="sre-dev-hivebox" className="sre-hivebox-extension margin-top--lg">
      <hr />
      <h2>SRE Dev Track — Complete Phases 1–7 Blueprint &amp; Lean Guardrails</h2>
      <div className="sre-badge-row" style={{ marginBottom: '0.85rem' }}>
        <SourceBadge type="extension" />
        <StatusBadge status="In Progress" />
      </div>

      <blockquote className="sre-callout-quote">
        <strong>Anti-Bloat &amp; CLI-vs-API Governance:</strong> All official <strong>Phases 1–7</strong> above remain
        intact verbatim. Phase 2 inside{' '}
        <a href="https://github.com/yossefbelal1/Hivebox" target="_blank" rel="noopener noreferrer">
          <code>yossefbelal1/Hivebox</code>
        </a>{' '}
        is strictly a verified <strong>CLI v0.0.1 milestone</strong> (NOT a REST API yet); REST APIs, Security CI Gates,
        Kubernetes Telemetry, Terraform/Valkey/Loki, Argo CD/Kyverno/DR, and the Standalone Phase 7 Capstone unlock
        sequentially in Phases 3–7.
      </blockquote>

      <HiveBoxLeanFlowDiagram />

      <h3>
        1. Documented Repository Baseline (<code>2026-12-12</code>)
      </h3>
      <ul>
        <li>
          <strong>
            Phase 1 (<code>Needs Review</code> — Tracked Independently of Module 1):
          </strong>{' '}
          Repository, <code>README.md</code>, <code>TODO.md</code>, GitHub Project #2 Kanban board,{' '}
          <code>main</code> ruleset, PRs <code>#25</code> &amp; <code>#27</code>, and 3 senseBox IDs exist; status stays{' '}
          <code>Needs Review</code> solely because live GitHub metadata shows <code>fork: false</code>.
        </li>
        <li>
          <strong>
            Phase 2 (<code>Completed</code> — CLI v0.0.1):
          </strong>{' '}
          <code>app.py</code> prints <code>HiveBox App Version: v0.0.1</code> inside <code>Dockerfile</code> (
          <code>python:3.11-slim</code>), <code>PR #6</code> merged, build (<code>8/8</code>) and container execution
          verified on RHEL 9.8.
        </li>
        <li>
          <strong>
            Phases 3–7 (<code>Not Started</code>):
          </strong>{' '}
          Gated sequentially behind Module 2 + Evidence Gate R0 closure.
        </li>
      </ul>

      <h3>2. Complete Phase 1–7 Engineering Specifications (Functional, Security, Observability &amp; Pass/Fail Tests)</h3>
      <div className="sre-table-wrap">
        <table className="sre-table">
          <thead>
            <tr>
              <th>Phase &amp; Status</th>
              <th>Functional Requirements &amp; Architecture</th>
              <th>Acceptance Criteria &amp; Pass/Failure Tests</th>
              <th>Security, Observability &amp; Evidence</th>
              <th>Excluded Tools</th>
            </tr>
          </thead>
          <tbody>
            {HIVEBOX_ENGINEERING_SPECS.map((spec) => (
              <tr key={spec.phase}>
                <td>
                  <strong>{spec.phase}</strong>
                  <div style={{ marginTop: '0.35rem' }}>
                    <StatusBadge status={spec.status} />
                  </div>
                  <div className="sre-mini-meta" style={{ marginTop: '0.25rem' }}>
                    <code>{spec.module}</code> · {spec.scopeStage}
                  </div>
                </td>
                <td>
                  {spec.functionalRequirements.map((req) => (
                    <div key={req} style={{ marginBottom: '0.35rem' }}>
                      {req}
                    </div>
                  ))}
                  <div className="sre-mini-meta">
                    <strong>Skills:</strong> {spec.matchedSkills.join(', ')}
                  </div>
                </td>
                <td>
                  <div style={{ marginBottom: '0.35rem' }}>
                    <strong>Pass:</strong> {spec.passAndFailureTests.pass}
                  </div>
                  <div style={{ marginBottom: '0.35rem' }}>
                    <strong>Fail Check:</strong> {spec.passAndFailureTests.fail}
                  </div>
                  <div className="sre-mini-meta">
                    <strong>Criteria:</strong> {spec.acceptanceCriteria.join(' · ')}
                  </div>
                </td>
                <td>
                  {spec.reviewableEvidence.join(' · ')}
                </td>
                <td className="sre-caveat">{spec.excludedTools.join(', ')}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <h3>3. Cross-Links to Capstone, Security &amp; Career Gates</h3>
      <ul>
        <li>
          <Link to="/foundations/module-07">Module 7 Graduation Capstone Specification</Link> — Standalone repository
          rules &amp; 11 deliverables outside HiveBox.
        </li>
        <li>
          <Link to="/sre-dev/cloud-security-finops">Cloud Security &amp; FinOps Matrix</Link> — Security &amp; cost
          guardrails enforced across Phases 3–7.
        </li>
        <li>
          <Link to="/sre-dev/platform-and-sre">Platform &amp; SRE Map (L1–L6 + 9 Competencies)</Link> ·{' '}
          <Link to="/sre-dev/career-readiness">Career Evidence Gates (R0–R5)</Link>
        </li>
      </ul>
    </section>
  );
};
