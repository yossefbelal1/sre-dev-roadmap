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
  const { overallRoadmapSummary, moduleBreakdowns, supportingItems } = metrics;
  const activeSupporting = supportingItems.find((s) => s.id === 'm2-python-libs-recall');

  return (
    <section className="rm-overview" aria-label="Dynamic DevOps Roadmap Overview">
      <div className="rm-hero-summary">
        <div className="rm-hero-summary__top">
          <div>
            <span className="rm-eyebrow">Official Dynamic DevOps Roadmap (Modules 1–7)</span>
            <h2 className="rm-hero-summary__title">
              Overall Progress: {overallRoadmapSummary.strictPct}% ({overallRoadmapSummary.completed}/
              {overallRoadmapSummary.total} Official Sections)
            </h2>
            <p className="rm-hero-summary__sub">
              Progress counts only explicitly confirmed official Roadmap Sections. Module Quizzes,
              Interview Questions, HiveBox phases, and supporting learning labs are tracked
              independently so percentages are never inflated.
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
            In Progress: <strong>{overallRoadmapSummary.inProgress}</strong>
          </span>
          <span>
            Needs Review: <strong>{overallRoadmapSummary.needsReview}</strong>
          </span>
          <span>
            Not Started: <strong>{overallRoadmapSummary.notStarted}</strong>
          </span>
          <span>
            Baseline Date: <strong>{PROGRESS_LEDGER.last_updated}</strong>
          </span>
        </div>

        {activeSupporting && (
          <div className="rm-checkpoint-strip">
            <span className="rm-checkpoint-label">Supporting Activity Checkpoint:</span>
            <span>
              Module 2 → Python DevOps Libraries → Checkpoint &amp; Practical Recall Lab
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
                  <span>Official Sections</span>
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
              </div>

              <div className="rm-gate-chips" aria-label={`Module ${bd.moduleNum} completion gates`}>
                {bd.quizItem && (
                  <span className="rm-gate-chip">
                    Quiz: <strong>{bd.quizItem.status}</strong>
                  </span>
                )}
                {bd.interviewItem && (
                  <span className="rm-gate-chip">
                    Interview: <strong>{bd.interviewItem.status}</strong>
                  </span>
                )}
                {bd.hiveboxItem && (
                  <span className="rm-gate-chip">
                    HiveBox P{bd.moduleNum}: <strong>{bd.hiveboxItem.status}</strong>
                  </span>
                )}
              </div>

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
