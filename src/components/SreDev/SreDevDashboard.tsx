import React, { useMemo, useState } from 'react';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';
import {
  BASELINE_DATE,
  CAREER_SEQUENCE_DIRECTIVE,
  CORE_MODULE_PROGRESS,
  ENGINEERING_PRINCIPLE,
  FIVE_DIMENSION_PROGRESS_MODEL,
  GOVERNING_STANDARD,
  HIVEBOX_PHASES_BASELINE,
  MODULE_2_CLOSURE_SEQUENCE,
  MODULE_2_DETAILED_STATUS,
  PROGRESS_LEDGER,
  ProgressStatus,
  SPRINT_CLOSURE_INVENTORY,
} from '../../data/sreDevData';
import { SourceBadge, StatusBadge } from './Badges';
import { computeDashboardMetrics } from '../../data/progressMetrics';
import { DashboardTabs, ProgressBarCard } from './DashboardTabs';

const STATUS_FILTERS: Array<'All' | ProgressStatus> = [
  'All',
  'In Progress',
  'Needs Review',
  'Completed',
  'Not Started',
  'Blocked',
];

export const SreDevDashboard: React.FC = () => {
  const [filter, setFilter] = useState<'All' | ProgressStatus>('All');
  const progressJsonUrl = useBaseUrl('/data/progress.json');
  const metrics = useMemo(() => computeDashboardMetrics(), []);

  const counts = useMemo(() => {
    const completedCore = CORE_MODULE_PROGRESS.filter((m) => m.status === 'Completed').length;
    const reviewCore = CORE_MODULE_PROGRESS.filter((m) => m.status === 'Needs Review').length;
    const inProgressCore = CORE_MODULE_PROGRESS.filter((m) => m.status === 'In Progress').length;
    const ledgerItems = PROGRESS_LEDGER.items;
    const hiveboxCompleted = ledgerItems.filter(
      (i) => i.category === 'hivebox' && i.status === 'Completed',
    ).length;
    const hiveboxTotal = ledgerItems.filter((i) => i.category === 'hivebox').length;
    const gatesPassed = ledgerItems.filter(
      (i) => i.category === 'gate' && i.status === 'Completed',
    ).length;
    const gatesTotal = ledgerItems.filter((i) => i.category === 'gate').length;
    return {
      completedCore,
      reviewCore,
      inProgressCore,
      totalCore: CORE_MODULE_PROGRESS.length,
      hiveboxCompleted,
      hiveboxTotal,
      gatesPassed,
      gatesTotal,
      totalLedgerItems: ledgerItems.length,
    };
  }, []);

  const filteredModules = useMemo(() => {
    if (filter === 'All') return CORE_MODULE_PROGRESS;
    return CORE_MODULE_PROGRESS.filter((m) => m.status === filter);
  }, [filter]);

  const trackedMilestones = useMemo(() => {
    const base = PROGRESS_LEDGER.items.filter(
      (item) => item.category === 'hivebox' || item.category === 'capstone' || item.category === 'gate',
    );
    if (filter === 'All') return base;
    return base.filter((item) => item.status === filter);
  }, [filter]);

  const recentHistory = useMemo(
    () => [...PROGRESS_LEDGER.history].reverse(),
    [],
  );

  const handleExportSnapshot = () => {
    const payload = {
      baselineDate: BASELINE_DATE,
      sourceNote: 'Read-only sanitized public snapshot synced from static/data/progress.json (private Master Profile excluded).',
      fiveDimensionModel: FIVE_DIMENSION_PROGRESS_MODEL,
      progressLedger: PROGRESS_LEDGER,
      coreModules: CORE_MODULE_PROGRESS,
      module2Details: MODULE_2_DETAILED_STATUS,
      hivebox: HIVEBOX_PHASES_BASELINE,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `sre-dev-evidence-snapshot-${BASELINE_DATE}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="sre-dash">
      <DashboardTabs active="overview" />

      <div className="sre-banner-standard">
        <div>
          <strong>Engineering Standard:</strong> {GOVERNING_STANDARD}
        </div>
        <div className="sre-banner-meta">
          <span>Path: <code>{CAREER_SEQUENCE_DIRECTIVE}</code></span>
        </div>
        <div className="sre-banner-meta">
          <span>Principle: <code>{ENGINEERING_PRINCIPLE}</code></span>
          <span>Documented Learning Baseline: <strong>{BASELINE_DATE}</strong></span>
        </div>
      </div>

      {/* Explicit Separation: Site Content Readiness vs Learner Progress */}
      <div className="sre-card">
        <div className="sre-card-label">5-Dimension Separation (Site Content Status != Learning Mastery)</div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th>Dimension</th>
                <th>Recorded State ({BASELINE_DATE})</th>
                <th>Strict Rule</th>
              </tr>
            </thead>
            <tbody>
              {FIVE_DIMENSION_PROGRESS_MODEL.map((row) => (
                <tr key={row.dimension}>
                  <td><strong>{row.dimension}</strong></td>
                  <td>{row.currentState}</td>
                  <td className="sre-caveat">{row.strictRule}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Top Answer Grid with Real Calculated Percentages */}
      <div className="sre-grid-4">
        <div className="sre-card">
          <div className="sre-card-label">Overall Dynamic Roadmap (M1–M7)</div>
          <div className="sre-card-value">
            {metrics.overallRoadmapSummary.completed}/{metrics.overallRoadmapSummary.total} Official Sections
          </div>
          <ProgressBarCard
            label="Roadmap Sections"
            strictPct={metrics.overallRoadmapSummary.strictPct}
            weightedPct={metrics.overallRoadmapSummary.strictPct}
            detail={`Modules Closed: ${counts.completedCore}/${counts.totalCore} · Needs Review: ${counts.reviewCore} · In Progress: ${counts.inProgressCore}`}
          />
          <div className="sre-card-links">
            <Link className="button button--sm button--primary" to="/foundations">
              Roadmap Overview
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/learning-progress">
              Learning Progress
            </Link>
          </div>
        </div>

        <div className="sre-card">
          <div className="sre-card-label">Active Stage: Module 2</div>
          <div className="sre-card-value">
            {metrics.module2Summary.completed}/{metrics.module2Summary.total} Reviewed · {metrics.module2Breakdown.subtopicCoverage.checked}/{metrics.module2Breakdown.subtopicCoverage.total} Subtopics
          </div>
          <ProgressBarCard
            label="Module 2 Sections"
            strictPct={metrics.module2Summary.strictPct}
            weightedPct={metrics.module2Summary.studiedPct}
            detail="Next Step: Module 2 -> Python DevOps Libraries Integrated Practical Recall Lab"
          />
          <div className="sre-card-links">
            <Link className="button button--sm button--secondary" to="/foundations/module-02">
              Open Module 2
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/next-actions">
              Study &amp; Practice
            </Link>
          </div>
        </div>

        <div className="sre-card">
          <div className="sre-card-label">HiveBox Project (P1–P7)</div>
          <div className="sre-card-value">
            HiveBox {counts.hiveboxCompleted}/{counts.hiveboxTotal} · Gates {counts.gatesPassed}/{counts.gatesTotal}
          </div>
          <ProgressBarCard
            label="HiveBox"
            strictPct={metrics.hiveboxSummary.strictPct}
            weightedPct={metrics.hiveboxSummary.weightedPct}
            detail="Phase 1 Completed (fork governance: Needs Review) · Phase 2 CLI v0.0.1 Completed"
          />
          <div className="sre-card-links">
            <Link className="button button--sm button--secondary" to="/sre-dev/hivebox">
              HiveBox Tracker
            </Link>
          </div>
        </div>

        <div className="sre-card">
          <div className="sre-card-label">Career Gates &amp; Experience</div>
          <div className="sre-card-value">
            {metrics.gateSummary.completed}/{metrics.gateSummary.total} Gates · 0 yrs Ops
          </div>
          <ProgressBarCard
            label="Gates R0–R5"
            strictPct={metrics.gateSummary.strictPct}
            weightedPct={metrics.gateSummary.weightedPct}
            detail="Next Gate: R0 (Foundation Ops). Unlocks after Module 2 closure."
          />
          <div className="sre-card-links">
            <Link className="button button--sm button--secondary" to="/sre-dev/career-readiness">
              Career Readiness
            </Link>
            <a href={progressJsonUrl} target="_blank" rel="noopener noreferrer">
              <code>progress.json</code>
            </a>
          </div>
        </div>
      </div>

      {/* Study Now vs Practice Now Executive Strip */}
      <div className="sre-split-2">
        <div className="sre-card">
          <div className="sre-list-head">
            <div className="sre-card-label">What to Study Right Now ({metrics.studyNowItems.length})</div>
            <Link to="/sre-dev/next-actions">Full Action Plan -&gt;</Link>
          </div>
          <ul className="sre-compact-list">
            {metrics.studyNowItems.map((item) => (
              <li key={item.id}>
                <div className="sre-list-head">
                  <strong>{item.title}</strong>
                  <StatusBadge status={item.status} />
                </div>
                <div className="sre-mini-meta">{item.notes}</div>
              </li>
            ))}
          </ul>
        </div>

        <div className="sre-card">
          <div className="sre-list-head">
            <div className="sre-card-label">What to Practice &amp; Apply Now ({metrics.practiceNowItems.length})</div>
            <Link to="/sre-dev/next-actions">Open Labs Queue -&gt;</Link>
          </div>
          <ul className="sre-compact-list">
            {metrics.practiceNowItems.slice(0, 4).map((item) => (
              <li key={item.id}>
                <div className="sre-list-head">
                  <strong>{item.title}</strong>
                  <StatusBadge status={item.status} />
                </div>
                <div className="sre-mini-meta">{item.notes}</div>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Filter & Controls */}
      <div className="sre-toolbar">
        <div className="sre-filter-group" role="group" aria-label="Filter modules by learner status">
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
        <button type="button" className="button button--sm button--secondary" onClick={handleExportSnapshot}>
          Export Baseline JSON
        </button>
      </div>

      {/* Core Modules Table */}
      <div className="sre-table-wrap">
        <table className="sre-table">
          <thead>
            <tr>
              <th>Module</th>
              <th>Track</th>
              <th>Track A Status</th>
              <th>Track B Ext Status</th>
              <th>Target Capability</th>
              <th>Recorded Evidence &amp; Caveat ({BASELINE_DATE})</th>
            </tr>
          </thead>
          <tbody>
            {filteredModules.map((mod) => (
              <tr key={mod.id}>
                <td>
                  <Link to={mod.route}><strong>{mod.title}</strong></Link>
                </td>
                <td><SourceBadge type={mod.source} /></td>
                <td><StatusBadge status={mod.status} /></td>
                <td><StatusBadge status={mod.trackBOperationalStatus} /></td>
                <td><code>{mod.targetCapability}</code></td>
                <td>
                  <div>{mod.evidenceSummary}</div>
                  <div className="sre-caveat">{mod.caveat}</div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Module 2 Closure Sequence */}
      <div className="sre-split-2">
        <div className="sre-card">
          <h3>Active Module 2 Breakdown (Track A vs Track B)</h3>
          <ul className="sre-compact-list">
            {MODULE_2_DETAILED_STATUS.map((item) => (
              <li key={item.topic}>
                <div className="sre-list-head">
                  <strong>{item.topic}</strong>
                  <StatusBadge status={item.status} />
                </div>
                <div className="sre-mini-meta">
                  <span>{item.classification}</span> · Target: <code>{item.targetCapability}</code> ·{' '}
                  Activity: {item.activityLevel.length > 0 ? item.activityLevel.join(', ') : 'None recorded'}
                </div>
              </li>
            ))}
          </ul>
        </div>

        <div className="sre-card">
          <h3>Module 2 Closure Sequence -&gt; Gate R0</h3>
          <ol className="sre-ordered-list">
            {MODULE_2_CLOSURE_SEQUENCE.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
          <div className="sre-card-links">
            <Link className="button button--sm button--primary" to="/foundations/module-02">
              Open Module 2
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/career-readiness">
              Career Evidence Gates
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/platform-and-sre">
              Platform &amp; SRE Map
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/ai-engineering">
              AI-Era Engineering
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/cloud-security-finops">
              Cloud Sec &amp; FinOps
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/ai-infrastructure">
              AI Infra (Post-M7)
            </Link>
          </div>
        </div>
      </div>

      {/* Automated Progress Ledger: HiveBox, Capstone & Readiness Gates */}
      <div className="sre-card">
        <div className="sre-list-head">
          <div className="sre-card-label">
            Automated Progress Tracker (<code>static/data/progress.json</code> — HiveBox P1–P7, Capstone &amp; Gates R0–R5)
          </div>
          <a href={progressJsonUrl} target="_blank" rel="noopener noreferrer">
            Open Sanitized JSON Source
          </a>
        </div>
        <p className="sre-mini-meta">
          {PROGRESS_LEDGER.experience_summary.separation_note}
        </p>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th>Item ID</th>
                <th>Milestone / Gate</th>
                <th>Scope</th>
                <th>Status</th>
                <th>Evidence &amp; Completion Date</th>
                <th>Notes</th>
              </tr>
            </thead>
            <tbody>
              {trackedMilestones.map((item) => (
                <tr key={item.id}>
                  <td><code>{item.id}</code></td>
                  <td>
                    <strong>{item.title}</strong>
                    <div className="sre-mini-meta">{item.track}</div>
                  </td>
                  <td><code>{item.experience_scope}</code></td>
                  <td><StatusBadge status={item.status} /></td>
                  <td>
                    {item.evidence_urls.length > 0 ? (
                      item.evidence_urls.map((url, idx) => (
                        <div key={url}>
                          <a href={url} target="_blank" rel="noopener noreferrer">
                            Evidence #{idx + 1}
                          </a>
                        </div>
                      ))
                    ) : (
                      <span className="sre-caveat">None yet</span>
                    )}
                    {item.completion_date && (
                      <div className="sre-mini-meta">Completed: {item.completion_date}</div>
                    )}
                  </td>
                  <td className="sre-caveat">{item.notes}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Append-Only Progress Audit History */}
      <div className="sre-card">
        <div className="sre-card-label">Audit History Log (Append-Only · Zero Unverified Completions)</div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Item ID</th>
                <th>Transition</th>
                <th>Evidence</th>
                <th>Source / Actor</th>
                <th>Notes</th>
              </tr>
            </thead>
            <tbody>
              {recentHistory.map((entry) => (
                <tr key={entry.entry_id}>
                  <td><code>{entry.timestamp}</code></td>
                  <td><code>{entry.item_id}</code></td>
                  <td>
                    <code>{entry.previous_status ?? 'None'}</code> -&gt; <StatusBadge status={entry.new_status} />
                  </td>
                  <td>
                    {entry.evidence_url ? (
                      <a href={entry.evidence_url} target="_blank" rel="noopener noreferrer">
                        Proof Link
                      </a>
                    ) : (
                      <span className="sre-caveat">N/A</span>
                    )}
                  </td>
                  <td>
                    <code>{entry.source}</code> ({entry.actor})
                  </td>
                  <td className="sre-caveat">{entry.notes}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Sprint P0-P2 Site Delivery Ledger */}
      <div className="sre-card">
        <div className="sre-card-label">P0 / P1-A / P1-B / P2 Site Delivery Ledger (Docs Complete != Learner Complete)</div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th>Phase</th>
                <th>Delivered Architecture &amp; Content</th>
                <th>Website Status</th>
                <th>Learner Status (Unchanged)</th>
                <th>Evidence Route</th>
              </tr>
            </thead>
            <tbody>
              {SPRINT_CLOSURE_INVENTORY.map((item) => (
                <tr key={item.phase}>
                  <td><strong>{item.phase}</strong></td>
                  <td>{item.deliverable}</td>
                  <td><StatusBadge status={item.websiteStatus} /></td>
                  <td className="sre-caveat">{item.learnerStatusNote}</td>
                  <td><code>{item.evidenceAnchor}</code></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
