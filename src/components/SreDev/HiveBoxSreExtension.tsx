import React, { useEffect, useMemo, useState } from 'react';
import Link from '@docusaurus/Link';
import Translate from '@docusaurus/Translate';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import { getHiveboxEngineeringSpecs } from '../../data/sreDevData';
import { SourceBadge, StatusBadge } from './Badges';
import { HiveBoxLeanFlowDiagram } from './Diagrams';

export const HiveBoxSreExtension: React.FC = () => {
  const [mounted, setMounted] = useState(false);
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;

  useEffect(() => {
    setMounted(true);
  }, []);

  const specs = useMemo(() => getHiveboxEngineeringSpecs(locale), [locale]);

  // Defer mounting until post-hydration so zero extra DOM nodes touch upstream HiveBox hydration offsets.
  if (!mounted) {
    return null;
  }

  return (
    <section id="sre-dev-hivebox" className="sre-hivebox-extension margin-top--lg">
      <hr />
      <h2>
        <Translate id="sreDev.hiveboxExt.heading">
          SRE Dev Track — Complete Phases 1–7 Blueprint &amp; Lean Guardrails
        </Translate>
      </h2>
      <div className="sre-badge-row" style={{ marginBottom: '0.85rem' }}>
        <SourceBadge type="extension" />
        <StatusBadge status="In Progress" />
      </div>

      <blockquote className="sre-callout-quote">
        <Translate
          id="sreDev.hiveboxExt.callout"
          values={{
            guardrailTitle: (
              <strong>
                <Translate id="sreDev.hiveboxExt.calloutTitle">Anti-Bloat &amp; CLI-vs-API Governance:</Translate>
              </strong>
            ),
            phasesBold: (
              <strong>
                <Translate id="sreDev.hiveboxExt.phases17">Phases 1–7</Translate>
              </strong>
            ),
            repoLink: (
              <a href="https://github.com/yossefbelal1/Hivebox" target="_blank" rel="noopener noreferrer">
                <code>yossefbelal1/Hivebox</code>
              </a>
            ),
            cliBold: (
              <strong>
                <Translate id="sreDev.hiveboxExt.cliMilestone">CLI v0.0.1 milestone</Translate>
              </strong>
            ),
          }}
        >
          {
            '{guardrailTitle} All official {phasesBold} above remain intact verbatim. Phase 2 inside {repoLink} is strictly a verified {cliBold} (NOT a REST API yet); REST APIs, Security CI Gates, Kubernetes Telemetry, Terraform/Valkey/Loki, Argo CD/Kyverno/DR, and the Standalone Phase 7 Capstone unlock sequentially in Phases 3–7.'
          }
        </Translate>
      </blockquote>

      <HiveBoxLeanFlowDiagram />

      <h3>
        <Translate id="sreDev.hiveboxExt.sec1Heading" values={{ date: <code>2026-12-12</code> }}>
          {'1. Documented Repository Baseline ({date})'}
        </Translate>
      </h3>
      <ul>
        <li>
          <strong>
            <Translate id="sreDev.hiveboxExt.p1Title">Phase 1 (Needs Review — Tracked Independently of Module 1):</Translate>
          </strong>{' '}
          <Translate id="sreDev.hiveboxExt.p1Body">
            Repository, README.md, TODO.md, GitHub Project #2 Kanban board, main ruleset, PRs #25 &amp; #27, and 3 senseBox IDs exist; status stays Needs Review solely because live GitHub metadata shows fork: false.
          </Translate>
        </li>
        <li>
          <strong>
            <Translate id="sreDev.hiveboxExt.p2Title">Phase 2 (Completed — CLI v0.0.1):</Translate>
          </strong>{' '}
          <Translate id="sreDev.hiveboxExt.p2Body">
            app.py prints HiveBox App Version: v0.0.1 inside Dockerfile (python:3.11-slim), PR #6 merged, build (8/8) and container execution verified on RHEL 9.8.
          </Translate>
        </li>
        <li>
          <strong>
            <Translate id="sreDev.hiveboxExt.p37Title">Phases 3–7 (Not Started):</Translate>
          </strong>{' '}
          <Translate id="sreDev.hiveboxExt.p37Body">
            Gated sequentially behind Module 2 + Evidence Gate R0 closure.
          </Translate>
        </li>
      </ul>

      <h3>
        <Translate id="sreDev.hiveboxExt.sec2Heading">
          2. Complete Phase 1–7 Engineering Specifications (Functional, Security, Observability &amp; Pass/Fail Tests)
        </Translate>
      </h3>
      <div className="sre-table-wrap">
        <table className="sre-table">
          <thead>
            <tr>
              <th><Translate id="sreDev.hiveboxExt.colPhase">Phase &amp; Status</Translate></th>
              <th><Translate id="sreDev.hiveboxExt.colFunc">Functional Requirements &amp; Architecture</Translate></th>
              <th><Translate id="sreDev.hiveboxExt.colAccept">Acceptance Criteria &amp; Pass/Failure Tests</Translate></th>
              <th><Translate id="sreDev.hiveboxExt.colEvidence">Security, Observability &amp; Evidence</Translate></th>
              <th><Translate id="sreDev.hiveboxExt.colExcluded">Excluded Tools</Translate></th>
            </tr>
          </thead>
          <tbody>
            {specs.map((spec) => (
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
                    <strong><Translate id="sreDev.hiveboxExt.skillsLabel">Skills:</Translate></strong> {spec.matchedSkills.join(', ')}
                  </div>
                </td>
                <td>
                  <div style={{ marginBottom: '0.35rem' }}>
                    <strong><Translate id="sreDev.hiveboxExt.passLabel">Pass:</Translate></strong> {spec.passAndFailureTests.pass}
                  </div>
                  <div style={{ marginBottom: '0.35rem' }}>
                    <strong><Translate id="sreDev.hiveboxExt.failLabel">Fail Check:</Translate></strong> {spec.passAndFailureTests.fail}
                  </div>
                  <div className="sre-mini-meta">
                    <strong><Translate id="sreDev.hiveboxExt.criteriaLabel">Criteria:</Translate></strong> {spec.acceptanceCriteria.join(' · ')}
                  </div>
                </td>
                <td>{spec.reviewableEvidence.join(' · ')}</td>
                <td className="sre-caveat">{spec.excludedTools.join(', ')}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <h3>
        <Translate id="sreDev.hiveboxExt.sec3Heading">
          3. Cross-Links to Capstone, Security &amp; Career Gates
        </Translate>
      </h3>
      <ul>
        <li>
          <Link to="/foundations/module-07">
            <Translate id="sreDev.hiveboxExt.linkM7">Module 7 Graduation Capstone Specification</Translate>
          </Link>{' '}
          — <Translate id="sreDev.hiveboxExt.linkM7Desc">Standalone repository rules &amp; 11 deliverables outside HiveBox.</Translate>
        </li>
        <li>
          <Link to="/sre-dev/cloud-security-finops">
            <Translate id="sreDev.hiveboxExt.linkSec">Cloud Security &amp; FinOps Matrix</Translate>
          </Link>{' '}
          — <Translate id="sreDev.hiveboxExt.linkSecDesc">Security &amp; cost guardrails enforced across Phases 3–7.</Translate>
        </li>
        <li>
          <Link to="/sre-dev/platform-and-sre">
            <Translate id="sreDev.hiveboxExt.linkPlatform">Platform &amp; SRE Map (L1–L6 + 9 Competencies)</Translate>
          </Link>{' '}
          ·{' '}
          <Link to="/sre-dev/career-readiness">
            <Translate id="sreDev.hiveboxExt.linkGates">Career Evidence Gates (R0–R5)</Translate>
          </Link>
        </li>
      </ul>
    </section>
  );
};
