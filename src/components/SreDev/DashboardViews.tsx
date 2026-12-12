import React, { useMemo, useState } from 'react';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';
import {
  BASELINE_DATE,
  CAREER_SEQUENCE_DIRECTIVE,
  CORE_MODULE_PROGRESS,
  EFFORT_HOURS_BREAKDOWN,
  HIVEBOX_ENGINEERING_SPECS,
  MODULE_2_CLOSURE_SEQUENCE,
  MODULE_2_DETAILED_STATUS,
  PROGRESS_LEDGER,
  ProgressStatus,
} from '../../data/sreDevData';
import { computeDashboardMetrics } from '../../data/progressMetrics';
import { SourceBadge, StatusBadge } from './Badges';
import { DashboardTabs, ProgressBarCard } from './DashboardTabs';

const STATUS_FILTERS: Array<'All' | ProgressStatus> = [
  'All',
  'In Progress',
  'Studied',
  'Quiz Completed',
  'Reviewed',
  'Needs Review',
  'Completed',
  'Not Started',
  'Blocked',
];

export const LearningProgressView: React.FC = () => {
  const [filter, setFilter] = useState<'All' | ProgressStatus>('All');
  const metrics = useMemo(() => computeDashboardMetrics(), []);
  const progressJsonUrl = useBaseUrl('/data/progress.json');

  const filteredModules = useMemo(() => {
    if (filter === 'All') return CORE_MODULE_PROGRESS;
    return CORE_MODULE_PROGRESS.filter((m) => m.status === filter);
  }, [filter]);

  const filteredM2 = useMemo(() => {
    if (filter === 'All') return MODULE_2_DETAILED_STATUS;
    return MODULE_2_DETAILED_STATUS.filter((m) => m.status === filter);
  }, [filter]);

  const moduleHistory = useMemo(
    () =>
      [...PROGRESS_LEDGER.history]
        .reverse()
        .filter((h) => h.item_id.startsWith('module-') || h.item_id.startsWith('m2-')),
    [],
  );

  return (
    <div className="sre-dash">
      <DashboardTabs active="learning" />

      <div className="sre-banner-standard">
        <div>
          <strong>Personal Learning Workflow (`Study → Adaptive Section Assessment → Review → Interview → Lab → HiveBox`):</strong>{' '}
          Official Roadmap percentage counts <strong>Reviewed/Completed official Sections / 51</strong> (while <code>Studied</code> tracks watched/read coverage separately). Explicit confirmation in ChatGPT updates learning progress with zero mandatory URLs or external evidence.
        </div>
        <div className="sre-banner-meta">
          <span>Active Stage: <strong>{PROGRESS_LEDGER.experience_summary.learning_stage}</strong></span>
          <span>Live Ops Experience: <strong>{PROGRESS_LEDGER.experience_summary.operational_experience_years} years</strong></span>
          <a href={progressJsonUrl} target="_blank" rel="noopener noreferrer">
            <code>progress.json</code>
          </a>
        </div>
      </div>

      <div className="sre-grid-4">
        <div className="sre-card">
          <div className="sre-card-label">Dynamic DevOps Roadmap (M1–M7)</div>
          <div className="sre-card-value">{metrics.overallRoadmapSummary.completed}/{metrics.overallRoadmapSummary.total} Reviewed Sections</div>
          <ProgressBarCard
            label="Overall Roadmap"
            strictPct={metrics.overallRoadmapSummary.strictPct}
            weightedPct={metrics.overallRoadmapSummary.studiedPct}
            detail={`Studied: ${metrics.overallRoadmapSummary.studied}/${metrics.overallRoadmapSummary.total} (${metrics.overallRoadmapSummary.studiedPct}%) · Needs Review: ${metrics.overallRoadmapSummary.needsReview}`}
          />
        </div>

        <div className="sre-card">
          <div className="sre-card-label">Module 2 Breakdown (8 Official Sections)</div>
          <div className="sre-card-value">{metrics.module2Summary.completed}/{metrics.module2Summary.total} Sections Reviewed</div>
          <ProgressBarCard
            label="Module 2"
            strictPct={metrics.module2Summary.strictPct}
            weightedPct={metrics.module2Summary.studiedPct}
            detail={`Studied: ${metrics.module2Summary.studied}/${metrics.module2Summary.total} · Subtopics: ${metrics.module2Breakdown.subtopicCoverage.checked}/${metrics.module2Breakdown.subtopicCoverage.total} · In Progress: ${metrics.module2Summary.inProgress}`}
          />
        </div>

        <div className="sre-card">
          <div className="sre-card-label">SRE Dev Extension (Track B)</div>
          <div className="sre-card-value">{metrics.extensionSummary.completed}/{metrics.extensionSummary.total} Extension Reviewed</div>
          <ProgressBarCard
            label="Extension Track"
            strictPct={metrics.extensionSummary.strictPct}
            weightedPct={metrics.supportingSummary.strictPct}
            detail={`Studied: ${metrics.extensionSummary.studied}/${metrics.extensionSummary.total} · Labs Closed: ${metrics.supportingSummary.completed}/${metrics.supportingSummary.total}`}
          />
        </div>

        <div className="sre-card">
          <div className="sre-card-label">Exact Next Study Milestone</div>
          <div className="sre-card-value">Python Libs Integrated Recall Lab</div>
          <p className="sre-card-note">
            Active checkpoint: Module 2 → Python DevOps Libraries Integrated Practical Recall Lab (theoretical coursework already Completed). Then complete Adaptive Section Assessments + Quiz + Interview to close Module 2.
          </p>
        </div>
      </div>

      <div className="sre-card">
        <div className="sre-card-label">Adaptive Section Assessment Policy (100% Topic Coverage · ≥ 90% Review Gate)</div>
        <p className="sre-mini-meta" style={{ marginBottom: '0.5rem' }}>
          Question counts scale dynamically to cover every official section topic via a coverage matrix (Small: 10–12 · Medium: 15–20 · Large: 20–30 · Dense/Complex: 30–40+ questions). Delivered interactively section-by-section with no answer keys exposed before submission.
        </p>
        <ul className="sre-compact-list">
          <li><strong>≥ 90% + 0 Critical Gaps + Full Topic Coverage + Mistakes Explained:</strong> Eligible for <code>Reviewed</code>.</li>
          <li><strong>80%–89%:</strong> Targeted remediation and reassessment required before <code>Reviewed</code>.</li>
          <li><strong>&lt; 80%:</strong> Concept review of weak topics required prior to another assessment.</li>
          <li><strong>Practical Separation:</strong> Passing a theoretical assessment never replaces practical verification or HiveBox gates.</li>
        </ul>
      </div>

      <div className="sre-toolbar">
        <div className="sre-filter-group" role="group" aria-label="Filter learning items by status">
          {STATUS_FILTERS.map((st) => (
            <button
              key={st}
              type="button"
              className={`button button--sm ${filter === st ? 'button--primary' : 'button--outline button--secondary'}`}
              onClick={() => setFilter(st)}
            >
              {st}
            </button>
          ))}
        </div>
      </div>

      <div className="sre-card">
        <div className="sre-card-label">Core Modules 1–7 Progress &amp; Weighted Coverage ({BASELINE_DATE})</div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th>Module</th>
                <th>Track A</th>
                <th>Track B Ext</th>
                <th>Coverage</th>
                <th>Evidence &amp; Caveat</th>
                <th>Next Action</th>
              </tr>
            </thead>
            <tbody>
              {filteredModules.map((mod) => {
                const pct = metrics.pctOfModule(`module-0${mod.id}`);
                const bd = metrics.moduleBreakdowns[mod.id - 1];
                return (
                  <tr key={mod.id}>
                    <td>
                      <Link to={mod.route}><strong>{mod.title}</strong></Link>
                      <div><SourceBadge type={mod.source} /></div>
                    </td>
                    <td><StatusBadge status={mod.status} /></td>
                    <td><StatusBadge status={mod.trackBOperationalStatus} /></td>
                    <td><strong>{pct}%</strong> <span className="sre-mini-meta">({bd ? `${bd.sectionSummary.completed}/${bd.sectionSummary.total}` : '0/0'})</span></td>
                    <td>
                      <div>{mod.evidenceSummary}</div>
                      <div className="sre-caveat">{mod.caveat}</div>
                    </td>
                    <td className="sre-caveat">{mod.nextAction}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      <div className="sre-card">
        <div className="sre-card-label">Active Module 2 Requirements — Study vs Practice Granular Ledger</div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th>Requirement</th>
                <th>Classification</th>
                <th>Status</th>
                <th>Target Capability</th>
                <th>Evidence or Remaining Gap</th>
              </tr>
            </thead>
            <tbody>
              {filteredM2.map((item) => (
                <tr key={item.topic}>
                  <td><strong>{item.topic}</strong></td>
                  <td><code>{item.classification}</code></td>
                  <td><StatusBadge status={item.status} /></td>
                  <td><code>{item.targetCapability}</code></td>
                  <td className="sre-caveat">{item.evidenceOrGap}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="sre-card">
        <div className="sre-card-label">Estimated Realistic Effort Breakdown (Study + Practice + Projects + Audits)</div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th>Module</th>
                <th>Study</th>
                <th>Labs</th>
                <th>Project</th>
                <th>Debug &amp; Quiz</th>
                <th>Review &amp; ADRs</th>
                <th>Realistic Range</th>
              </tr>
            </thead>
            <tbody>
              {EFFORT_HOURS_BREAKDOWN.map((row) => (
                <tr key={row.module}>
                  <td><strong>{row.module}</strong></td>
                  <td>{row.studyHours}</td>
                  <td>{row.labsHours}</td>
                  <td>{row.projectHours}</td>
                  <td>{row.debugQuizHours}</td>
                  <td>{row.reviewAdrHours}</td>
                  <td><strong>{row.totalBand}</strong></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {moduleHistory.length > 0 && (
          <p className="sre-mini-meta">
            Module history entries logged: {moduleHistory.length}. Full append-only ledger lives in Overview.
          </p>
        )}
      </div>
    </div>
  );
};

export const HiveBoxDashboardView: React.FC = () => {
  const [filter, setFilter] = useState<'All' | ProgressStatus>('All');
  const metrics = useMemo(() => computeDashboardMetrics(), []);

  const filteredSpecs = useMemo(() => {
    if (filter === 'All') return HIVEBOX_ENGINEERING_SPECS;
    return HIVEBOX_ENGINEERING_SPECS.filter((p) => p.status === filter);
  }, [filter]);

  const hiveboxHistory = useMemo(
    () => [...PROGRESS_LEDGER.history].reverse().filter((h) => h.item_id.startsWith('hivebox-')),
    [],
  );

  return (
    <div className="sre-dash">
      <DashboardTabs active="hivebox" />

      <div className="sre-banner-standard">
        <div>
          <strong>HiveBox Engineering Scope Guardrail:</strong> Phase 2 is strictly a{' '}
          <strong>containerized CLI v0.0.1</strong> (not a REST API). Phases 3–7 add REST API, Kubernetes telemetry, Terraform + Valkey/S3, GitOps + SLOs, and standalone Capstone transition sequentially.
        </div>
        <div className="sre-banner-meta">
          <span>Target Repo: <a href="https://github.com/yossefbelal1/Hivebox" target="_blank" rel="noopener noreferrer"><code>yossefbelal1/Hivebox</code></a></span>
          <span>Official Spec: <Link to="/projects/hivebox">Open Official HiveBox Guide</Link></span>
        </div>
      </div>

      <div className="sre-grid-4">
        <div className="sre-card">
          <div className="sre-card-label">HiveBox Phases Completed</div>
          <div className="sre-card-value">{metrics.hiveboxSummary.completed}/{metrics.hiveboxSummary.total} Phases</div>
          <ProgressBarCard
            label="HiveBox P1–P7"
            strictPct={metrics.hiveboxSummary.strictPct}
            weightedPct={metrics.hiveboxSummary.weightedPct}
            detail={`Needs Review: ${metrics.hiveboxSummary.needsReview} · Completed: ${metrics.hiveboxSummary.completed} · Not Started: ${metrics.hiveboxSummary.notStarted}`}
          />
        </div>

        <div className="sre-card">
          <div className="sre-card-label">Phase 1 Completion &amp; Governance</div>
          <div className="sre-card-value">Phase 1 {metrics.hiveboxItems.find((i) => i.id === 'hivebox-phase-1')?.status ?? 'Completed'}</div>
          <StatusBadge status={metrics.hiveboxItems.find((i) => i.id === 'hivebox-phase-1')?.status ?? 'Completed'} />
          <p className="sre-card-note">
            PRs #25/#27, Kanban board &amp; branch protection completed. Separate Governance Note ({metrics.hiveboxItems.find((i) => i.id === 'hivebox-phase-1')?.governance_note?.status ?? 'Needs Review'}): <code>fork: false</code>.
          </p>
        </div>

        <div className="sre-card">
          <div className="sre-card-label">Phase 2 Deliverable</div>
          <div className="sre-card-value">CLI v0.0.1</div>
          <StatusBadge status="Completed" />
          <p className="sre-card-note">
            Docker 29.9.3 build &amp; container run verified via PR #6 on RHEL 9.8.
          </p>
        </div>

        <div className="sre-card">
          <div className="sre-card-label">Next HiveBox Build</div>
          <div className="sre-card-value">Phase 3: FastAPI REST + CI</div>
          <StatusBadge status="Not Started" />
          <p className="sre-card-note">
            Starts only after Module 2 + Gate R0 closure: <code>/version</code>, <code>/temperature</code>, pytest, gitleaks, Trivy.
          </p>
        </div>
      </div>

      <div className="sre-card">
        <div className="sre-card-label">Adaptive Section Assessment Policy (100% Topic Coverage · ≥ 90% Review Gate)</div>
        <p className="sre-mini-meta" style={{ marginBottom: '0.5rem' }}>
          Question counts scale dynamically to cover every official section topic via a coverage matrix (Small: 10–12 · Medium: 15–20 · Large: 20–30 · Dense/Complex: 30–40+ questions). Delivered interactively section-by-section with no answer keys exposed before submission.
        </p>
        <ul className="sre-compact-list">
          <li><strong>≥ 90% + 0 Critical Gaps + Full Topic Coverage + Mistakes Explained:</strong> Eligible for <code>Reviewed</code>.</li>
          <li><strong>80%–89%:</strong> Targeted remediation and reassessment required before <code>Reviewed</code>.</li>
          <li><strong>&lt; 80%:</strong> Concept review of weak topics required prior to another assessment.</li>
          <li><strong>Practical Separation:</strong> Passing a theoretical assessment never replaces practical verification or HiveBox gates.</li>
        </ul>
      </div>

      <div className="sre-toolbar">
        <div className="sre-filter-group" role="group" aria-label="Filter HiveBox phases by status">
          {STATUS_FILTERS.map((st) => (
            <button
              key={st}
              type="button"
              className={`button button--sm ${filter === st ? 'button--primary' : 'button--outline button--secondary'}`}
              onClick={() => setFilter(st)}
            >
              {st}
            </button>
          ))}
        </div>
      </div>

      <div className="sre-gates-grid">
        {filteredSpecs.map((spec, idx) => {
          const itemId = `hivebox-phase-${idx + 1}`;
          const ledgerItem = metrics.hiveboxItems.find((i) => i.title.includes(`Phase ${idx + 1}:`));
          return (
            <div key={spec.phase} className="sre-card sre-gate-card">
              <div className="sre-list-head">
                <strong>{spec.phase}</strong>
                <StatusBadge status={spec.status} />
              </div>
              <div className="sre-mini-meta">
                <code>{spec.module}</code> · <code>{ledgerItem?.id ?? itemId}</code> · Skills: {spec.matchedSkills.join(' · ')}
              </div>
              <ul className="sre-compact-list" style={{ marginTop: '0.5rem' }}>
                <li><strong>Requirements:</strong> {spec.functionalRequirements.join(' ')}</li>
                <li><strong>Pass Check:</strong> {spec.passAndFailureTests.pass}</li>
                <li><strong>Failure Check:</strong> {spec.passAndFailureTests.fail}</li>
                <li><strong>Evidence:</strong> {spec.reviewableEvidence.join(' · ')}</li>
                <li className="sre-caveat"><strong>Excluded Here:</strong> {spec.excludedTools.join(', ')}</li>
              </ul>
            </div>
          );
        })}
      </div>

      <div className="sre-card">
        <div className="sre-card-label">HiveBox History Trail ({hiveboxHistory.length} Recorded Transitions)</div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Item ID</th>
                <th>Transition</th>
                <th>Evidence</th>
                <th>Notes</th>
              </tr>
            </thead>
            <tbody>
              {hiveboxHistory.map((h) => (
                <tr key={h.entry_id}>
                  <td><code>{h.timestamp}</code></td>
                  <td><code>{h.item_id}</code></td>
                  <td><code>{h.previous_status ?? 'None'}</code> -&gt; <StatusBadge status={h.new_status} /></td>
                  <td>
                    {h.evidence_url ? (
                      <a href={h.evidence_url} target="_blank" rel="noopener noreferrer">Proof</a>
                    ) : 'N/A'}
                  </td>
                  <td className="sre-caveat">{h.notes}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export const NextActionsView: React.FC = () => {
  const metrics = useMemo(() => computeDashboardMetrics(), []);

  return (
    <div className="sre-dash">
      <DashboardTabs active="next-actions" />

      <div className="sre-banner-standard">
        <div>
          <strong>Execution Discipline:</strong> Stay locked on closing <strong>Module 2 -&gt; Gate R0</strong>{' '}
          before touching Kubernetes, Terraform, Argo CD, or AI Infrastructure. Career Path:{' '}
          <code>{CAREER_SEQUENCE_DIRECTIVE}</code>.
        </div>
        <div className="sre-banner-meta">
          <span>Overall Roadmap: <strong>{metrics.overallRoadmapSummary.strictPct}%</strong></span>
          <span>Module 2 Sections: <strong>{metrics.module2Summary.strictPct}%</strong></span>
          <span>HiveBox Progress: <strong>{metrics.hiveboxSummary.strictPct}%</strong></span>
          <span>Gates Unlocked: <strong>{metrics.gateSummary.strictPct}%</strong></span>
        </div>
      </div>

      <div className="sre-split-2">
        <div className="sre-card">
          <h3>Study Right Now (Theory &amp; Concept Gaps)</h3>
          <p className="sre-mini-meta">
            Core concepts that are currently In Progress or Needs Review in <code>progress.json</code>:
          </p>
          <ul className="sre-compact-list">
            {metrics.studyNowItems.map((item) => (
              <li key={item.id}>
                <div className="sre-list-head">
                  <strong>{item.title}</strong>
                  <StatusBadge status={item.status} />
                </div>
                <div className="sre-mini-meta"><code>{item.id}</code> · {item.notes}</div>
              </li>
            ))}
          </ul>
        </div>

        <div className="sre-card">
          <h3>Practice &amp; Apply Right Now (Hands-On Labs)</h3>
          <p className="sre-mini-meta">
            Required hands-on deliverables to turn watched material into verifiable operational proof:
          </p>
          <ul className="sre-compact-list">
            {metrics.practiceNowItems.map((item) => (
              <li key={item.id}>
                <div className="sre-list-head">
                  <strong>{item.title}</strong>
                  <StatusBadge status={item.status} />
                </div>
                <div className="sre-mini-meta"><code>{item.id}</code> · {item.notes}</div>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="sre-split-2">
        <div className="sre-card">
          <h3>Ordered Closure Sequence -&gt; Gate R0</h3>
          <ol className="sre-ordered-list">
            {MODULE_2_CLOSURE_SEQUENCE.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
        </div>

        <div className="sre-card">
          <h3>Next Milestones Queued Behind Closure</h3>
          <ul className="sre-compact-list">
            {metrics.unblockedNextUp.map((item) => (
              <li key={item.id}>
                <div className="sre-list-head">
                  <strong>{item.title}</strong>
                  <StatusBadge status={item.status} />
                </div>
                <div className="sre-mini-meta"><code>{item.id}</code> · {item.notes}</div>
              </li>
            ))}
          </ul>
          <div className="sre-card-links" style={{ marginTop: '0.8rem' }}>
            <Link className="button button--sm button--primary" to="/foundations/module-02">
              Open Module 2
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/career-readiness">
              Review Gate R0 Spec
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/deployment-automation">
              ChatGPT Auto-Update Setup
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};
