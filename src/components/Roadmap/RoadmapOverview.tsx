import React, { useMemo } from 'react';
import Link from '@docusaurus/Link';
import { PROGRESS_LEDGER } from '../../data/progressLedger';
import { computeDashboardMetrics } from '../../data/progressMetrics';
import { StatusBadge } from '../SreDev/Badges';

const MODULE_SUMMARIES: Record<number, { shortGoal: string; focus: string }> = {
  1: {
    shortGoal: 'DevOps paradigm, SDLC, Agile, Change Management, DevSecOps Pillars & T-Shaped skills.',
    focus: 'Software Production 50% · DevOps Methodology 50%',
  },
  2: {
    shortGoal: 'Python fundamentals, dev tooling, Git basics, Linux, CLI tools, Bash & Docker basics.',
    focus: 'Code 40% · Operating System 40% · Containers 20%',
  },
  3: {
    shortGoal: 'Requirements, modularity, QA/unit tests, Docker best practices, GitHub Actions & CI gates.',
    focus: 'Planning 12.5% · Code 37.5% · Containers 12.5% · CI 37.5%',
  },
  4: {
    shortGoal: 'Twelve-Factor App, REST APIs, CI best practices, Kubernetes core, Observability, CD & Cloud.',
    focus: 'Planning 12.5% · Code 25% · K8s 12.5% · Observability 12.5% · CD 25% · Infra 12.5%',
  },
  5: {
    shortGoal: 'External systems, integration tests, IaC & Terraform, K8s config, Log aggregation & CD best practices.',
    focus: 'Planning 12.5% · Code 25% · Infra 25% · Containers 12.5% · Observability 12.5% · CD 12.5%',
  },
  6: {
    shortGoal: 'Retrospectives, performance optimization, supply chain security, multi-env, Operators & GitOps.',
    focus: 'Planning · Code · Infra · Containers · CI · CD · GitOps (Argo CD)',
  },
  7: {
    shortGoal: 'Standalone MVP Capstone combining requirements, planning, full implementation, and review.',
    focus: 'Requirements 20% · Planning 15% · Implementation 40% · Review 25%',
  },
};

export const RoadmapOverview: React.FC = () => {
  const metrics = useMemo(() => computeDashboardMetrics(), []);
  const { overallRoadmapSummary, extensionSummary, moduleBreakdowns, supportingItems } = metrics;
  const activeSupporting = supportingItems.find((s) => s.id === 'm2-python-libs-recall');

  return (
    <section className="rm-overview" aria-label="Dynamic DevOps Roadmap Overview">
      <div className="rm-hero-summary">
        <div className="rm-hero-summary__top">
          <div>
            <span className="rm-eyebrow">Official Dynamic DevOps Roadmap (Modules 1–7)</span>
            <h2 className="rm-hero-summary__title">
              Official Progress: {overallRoadmapSummary.strictPct}% ({overallRoadmapSummary.completed}/
              {overallRoadmapSummary.total} Reviewed Sections)
            </h2>
            <p className="rm-hero-summary__sub">
              Official Roadmap percentage tracks only reviewed/completed official Sections (Study →
              Adaptive Section Assessment → Review). Studied sections ({overallRoadmapSummary.studied}/
              {overallRoadmapSummary.total}) are tracked separately from understanding/review, and SRE
              Dev Extension progress is shown in its own counter below.
            </p>
          </div>
          <div className="rm-hero-summary__actions">
            <Link className="button button--primary" to="/sre-dev">
              SRE Dev Dashboard
            </Link>
            <Link className="button button--secondary" to="/foundations/module-02">
              Resume Module 2
            </Link>
          </div>
        </div>

        <div className="rm-bar-track" aria-label="Overall Roadmap Section Progress">
          <div
            className="rm-bar-fill"
            style={{ width: `${Math.max(overallRoadmapSummary.strictPct, 2)}%` }}
          />
        </div>

        <div className="rm-hero-meta">
          <span>
            Studied: <strong>{overallRoadmapSummary.studied}/{overallRoadmapSummary.total}</strong> ({overallRoadmapSummary.studiedPct}%)
          </span>
          <span>
            Reviewed / Mastered: <strong>{overallRoadmapSummary.completed}/{overallRoadmapSummary.total}</strong> ({overallRoadmapSummary.strictPct}%)
          </span>
          <span>
            In Progress: <strong>{overallRoadmapSummary.inProgress}</strong>
          </span>
          <span>
            Needs Review: <strong>{overallRoadmapSummary.needsReview}</strong>
          </span>
          <span>
            SRE Dev Extension: <strong>{extensionSummary.completed}/{extensionSummary.total} ({extensionSummary.strictPct}%)</strong>
          </span>
          <span>
            Baseline Date: <strong>{PROGRESS_LEDGER.last_updated}</strong>
          </span>
        </div>

        {activeSupporting && (
          <div className="rm-checkpoint-strip">
            <span className="rm-checkpoint-label">Exact Next Learning Step:</span>
            <span>
              {activeSupporting.title}
            </span>
            <StatusBadge status={activeSupporting.status} />
          </div>
        )}
      </div>

      <div className="rm-modules-grid">
        {moduleBreakdowns.map((bd) => {
          const info = MODULE_SUMMARIES[bd.moduleNum];
          const title = bd.moduleItem?.title ?? `Module ${bd.moduleNum}`;
          return (
            <article key={bd.moduleId} className="rm-module-card">
              <div className="rm-module-card__head">
                <span className="rm-module-num">Module {bd.moduleNum}</span>
                <StatusBadge status={bd.status} />
              </div>

              <h3 className="rm-module-card__title">{title}</h3>
              {info && <p className="rm-module-card__desc">{info.shortGoal}</p>}

              <div className="rm-module-card__progress">
                <div className="rm-progress-row">
                  <span>Official Sections (Reviewed)</span>
                  <strong>
                    {bd.sectionSummary.completed}/{bd.sectionSummary.total} ({bd.sectionSummary.strictPct}%)
                  </strong>
                </div>
                <div className="rm-bar-track rm-bar-track--sm">
                  <div
                    className="rm-bar-fill"
                    style={{
                      width: `${bd.sectionSummary.strictPct > 0 ? bd.sectionSummary.strictPct : 0}%`,
                    }}
                  />
                </div>
                <div className="rm-progress-subrow">
                  <span>
                    Studied: {bd.sectionSummary.studied}/{bd.sectionSummary.total}
                    {bd.subtopicCoverage.total > 0
                      ? ` · Subtopics: ${bd.subtopicCoverage.checked}/${bd.subtopicCoverage.total}`
                      : ''}
                  </span>
                  <span>
                    Track B Extension: {bd.extensionSummary.completed}/{bd.extensionSummary.total}
                    {bd.extensionSummary.needsReview > 0 ? ` (${bd.extensionSummary.needsReview} Needs Review)` : ''}
                  </span>
                </div>
              </div>

              <div className="rm-gate-chips" aria-label={`Module ${bd.moduleNum} learning workflow`}>
                <span className="rm-gate-chip">
                  Quiz: <strong>{bd.quizItem ? bd.quizItem.status : 'Not Applicable'}</strong>
                </span>
                {bd.interviewItem && (
                  <span className="rm-gate-chip">
                    Interview: <strong>{bd.interviewItem.status}</strong>
                  </span>
                )}
                {bd.officialPracticalLabs.length > 0 && (
                  <span className="rm-gate-chip">
                    Official Labs: <strong>{bd.officialPracticalLabs.filter((l) => l.status === 'Completed').length}/{bd.officialPracticalLabs.length}</strong>
                  </span>
                )}
                {bd.extensionLabs.length > 0 && (
                  <span className="rm-gate-chip">
                    Track B Labs: <strong>{bd.extensionLabs.filter((l) => l.status === 'Completed').length}/{bd.extensionLabs.length}</strong>
                  </span>
                )}
                {bd.hiveboxItem && (
                  <span className="rm-gate-chip">
                    HiveBox P{bd.moduleNum}: <strong>{bd.hiveboxItem.status}</strong>
                  </span>
                )}
              </div>

              {bd.governanceNote && (
                <div className="rm-gov-note">
                  <strong>Repo Governance Note ({bd.governanceNote.status}):</strong>{' '}
                  {bd.governanceNote.note}
                </div>
              )}

              {info && <div className="rm-module-card__focus">{info.focus}</div>}

              <div className="rm-module-card__footer">
                <Link className="button button--sm button--primary rm-open-btn" to={bd.route}>
                  Open Module →
                </Link>
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
};
