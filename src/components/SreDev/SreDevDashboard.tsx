import React, { useMemo, useState } from 'react';
import Link from '@docusaurus/Link';
import Translate, { translate } from '@docusaurus/Translate';
import useBaseUrl from '@docusaurus/useBaseUrl';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {
  BASELINE_DATE,
  ENGINEERING_PRINCIPLE,
  getCapabilityLabel,
  getCareerSequenceDirective,
  getClassificationLabel,
  getCoreModuleProgress,
  getExperienceScopeLabel,
  getFiveDimensionProgressModel,
  getGoverningStandard,
  getHiveboxPhasesBaseline,
  getModule2ClosureSequence,
  getModule2DetailedStatus,
  getSprintClosureInventory,
  getStatusLabel,
  PROGRESS_LEDGER,
  ProgressStatus,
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
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const progressJsonUrl = useBaseUrl('/data/progress.json');
  const metrics = useMemo(() => computeDashboardMetrics(), []);

  const governingStandard = useMemo(() => getGoverningStandard(locale), [locale]);
  const careerDirective = useMemo(() => getCareerSequenceDirective(locale), [locale]);
  const fiveDimensions = useMemo(() => getFiveDimensionProgressModel(locale), [locale]);
  const coreModules = useMemo(() => getCoreModuleProgress(locale), [locale]);
  const m2Details = useMemo(() => getModule2DetailedStatus(locale), [locale]);
  const closureSequence = useMemo(() => getModule2ClosureSequence(locale), [locale]);
  const hiveboxBaseline = useMemo(() => getHiveboxPhasesBaseline(locale), [locale]);
  const sprintClosure = useMemo(() => getSprintClosureInventory(locale), [locale]);

  const counts = useMemo(() => {
    const completedCore = coreModules.filter((m) => m.status === 'Completed').length;
    const reviewCore = coreModules.filter((m) => m.status === 'Needs Review').length;
    const inProgressCore = coreModules.filter((m) => m.status === 'In Progress').length;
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
      totalCore: coreModules.length,
      hiveboxCompleted,
      hiveboxTotal,
      gatesPassed,
      gatesTotal,
      totalLedgerItems: ledgerItems.length,
    };
  }, [coreModules]);

  const filteredModules = useMemo(() => {
    if (filter === 'All') return coreModules;
    return coreModules.filter((m) => m.status === filter);
  }, [coreModules, filter]);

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
      fiveDimensionModel: fiveDimensions,
      progressLedger: PROGRESS_LEDGER,
      coreModules,
      module2Details: m2Details,
      hivebox: hiveboxBaseline,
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
          <strong><Translate id="sreDev.dash.engStandardLabel">Engineering Standard:</Translate></strong>{' '}
          {governingStandard}
        </div>
        <div className="sre-banner-meta">
          <span>
            <Translate id="sreDev.dash.pathLabel">Path:</Translate> <code>{careerDirective}</code>
          </span>
        </div>
        <div className="sre-banner-meta">
          <span>
            <Translate id="sreDev.dash.principleLabel">Principle:</Translate>{' '}
            <code dir="ltr">{ENGINEERING_PRINCIPLE}</code>
          </span>
          <span>
            <Translate id="sreDev.dash.baselineLabel">Documented Learning Baseline:</Translate>{' '}
            <strong>{BASELINE_DATE}</strong>
          </span>
        </div>
      </div>

      {/* Explicit Separation: Site Content Readiness vs Learner Progress */}
      <div className="sre-card">
        <div className="sre-card-label">
          <Translate id="sreDev.dash.fiveDimTitle">
            5-Dimension Separation (Site Content Status != Learning Mastery)
          </Translate>
        </div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th><Translate id="sreDev.dash.colDimension">Dimension</Translate></th>
                <th>
                  <Translate id="sreDev.dash.colRecordedState" values={{ date: BASELINE_DATE }}>
                    {'Recorded State ({date})'}
                  </Translate>
                </th>
                <th><Translate id="sreDev.dash.colStrictRule">Strict Rule</Translate></th>
              </tr>
            </thead>
            <tbody>
              {fiveDimensions.map((row) => (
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
          <div className="sre-card-label">
            <Translate id="sreDev.dash.cardOverallLabel">Overall Dynamic Roadmap (M1–M7)</Translate>
          </div>
          <div className="sre-card-value">
            <Translate
              id="sreDev.dash.cardOverallValue"
              values={{
                completed: metrics.overallRoadmapSummary.completed,
                total: metrics.overallRoadmapSummary.total,
              }}
            >
              {'{completed}/{total} Official Sections'}
            </Translate>
          </div>
          <ProgressBarCard
            label={translate({ id: 'sreDev.dash.barRoadmapLabel', message: 'Roadmap Sections' })}
            strictPct={metrics.overallRoadmapSummary.strictPct}
            weightedPct={metrics.overallRoadmapSummary.strictPct}
            detail={translate(
              {
                id: 'sreDev.dash.barRoadmapDetail',
                message: 'Modules Closed: {closed}/{total} · Needs Review: {review} · In Progress: {inProgress}',
              },
              {
                closed: counts.completedCore,
                total: counts.totalCore,
                review: counts.reviewCore,
                inProgress: counts.inProgressCore,
              },
            )}
          />
          <div className="sre-card-links">
            <Link className="button button--sm button--primary" to="/foundations">
              <Translate id="sreDev.dash.btnRoadmapOverview">Roadmap Overview</Translate>
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/learning-progress">
              <Translate id="sreDev.tabs.learning">Learning Progress</Translate>
            </Link>
          </div>
        </div>

        <div className="sre-card">
          <div className="sre-card-label">
            <Translate id="sreDev.dash.cardM2Label">Active Stage: Module 2</Translate>
          </div>
          <div className="sre-card-value">
            <Translate
              id="sreDev.dash.cardM2Value"
              values={{
                completed: metrics.module2Summary.completed,
                total: metrics.module2Summary.total,
                subChecked: metrics.module2Breakdown.subtopicCoverage.checked,
                subTotal: metrics.module2Breakdown.subtopicCoverage.total,
              }}
            >
              {'{completed}/{total} Reviewed · {subChecked}/{subTotal} Subtopics'}
            </Translate>
          </div>
          <ProgressBarCard
            label={translate({ id: 'sreDev.dash.barM2Label', message: 'Module 2 Sections' })}
            strictPct={metrics.module2Summary.strictPct}
            weightedPct={metrics.module2Summary.studiedPct}
            detail={translate({
              id: 'sreDev.dash.barM2Detail',
              message: 'Next Step: Module 2 -> Python DevOps Libraries Integrated Practical Recall Lab',
            })}
          />
          <div className="sre-card-links">
            <Link className="button button--sm button--secondary" to="/foundations/module-02">
              <Translate id="sreDev.btn.openModule2">Open Module 2</Translate>
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/next-actions">
              <Translate id="sreDev.dash.btnStudyPractice">Study &amp; Practice</Translate>
            </Link>
          </div>
        </div>

        <div className="sre-card">
          <div className="sre-card-label">
            <Translate id="sreDev.dash.cardHiveboxLabel">HiveBox Project (P1–P7)</Translate>
          </div>
          <div className="sre-card-value">
            <Translate
              id="sreDev.dash.cardHiveboxValue"
              values={{
                hbDone: counts.hiveboxCompleted,
                hbTotal: counts.hiveboxTotal,
                gDone: counts.gatesPassed,
                gTotal: counts.gatesTotal,
              }}
            >
              {'HiveBox {hbDone}/{hbTotal} · Gates {gDone}/{gTotal}'}
            </Translate>
          </div>
          <ProgressBarCard
            label="HiveBox"
            strictPct={metrics.hiveboxSummary.strictPct}
            weightedPct={metrics.hiveboxSummary.weightedPct}
            detail={translate({
              id: 'sreDev.dash.barHiveboxDetail',
              message: 'Phase 1 Completed (fork governance: Needs Review) · Phase 2 CLI v0.0.1 Completed',
            })}
          />
          <div className="sre-card-links">
            <Link className="button button--sm button--secondary" to="/sre-dev/hivebox">
              <Translate id="sreDev.dash.btnHiveboxTracker">HiveBox Tracker</Translate>
            </Link>
          </div>
        </div>

        <div className="sre-card">
          <div className="sre-card-label">
            <Translate id="sreDev.dash.cardGatesLabel">Career Gates &amp; Experience</Translate>
          </div>
          <div className="sre-card-value">
            <Translate
              id="sreDev.dash.cardGatesValue"
              values={{
                done: metrics.gateSummary.completed,
                total: metrics.gateSummary.total,
              }}
            >
              {'{done}/{total} Gates · 0 yrs Ops'}
            </Translate>
          </div>
          <ProgressBarCard
            label={translate({ id: 'sreDev.dash.barGatesLabel', message: 'Gates R0–R5' })}
            strictPct={metrics.gateSummary.strictPct}
            weightedPct={metrics.gateSummary.weightedPct}
            detail={translate({
              id: 'sreDev.dash.barGatesDetail',
              message: 'Next Gate: R0 (Foundation Ops). Unlocks after Module 2 closure.',
            })}
          />
          <div className="sre-card-links">
            <Link className="button button--sm button--secondary" to="/sre-dev/career-readiness">
              <Translate id="sreDev.tabs.career">Career Readiness</Translate>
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
            <div className="sre-card-label">
              <Translate id="sreDev.dash.studyNowLabel" values={{ count: metrics.studyNowItems.length }}>
                {'What to Study Right Now ({count})'}
              </Translate>
            </div>
            <Link to="/sre-dev/next-actions">
              <Translate id="sreDev.dash.fullActionPlan">Full Action Plan -&gt;</Translate>
            </Link>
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
            <div className="sre-card-label">
              <Translate id="sreDev.dash.practiceNowLabel" values={{ count: metrics.practiceNowItems.length }}>
                {'What to Practice & Apply Now ({count})'}
              </Translate>
            </div>
            <Link to="/sre-dev/next-actions">
              <Translate id="sreDev.dash.openLabsQueue">Open Labs Queue -&gt;</Translate>
            </Link>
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
        <div
          className="sre-filter-group"
          role="group"
          aria-label={translate({
            id: 'sreDev.dash.filterAria',
            message: 'Filter modules by learner status',
          })}
        >
          {STATUS_FILTERS.map((st) => (
            <button
              key={st}
              type="button"
              className={`button button--sm ${filter === st ? 'button--primary' : 'button--outline button--secondary'}`}
              onClick={() => setFilter(st)}
            >
              {st === 'All'
                ? translate({ id: 'sreDev.filter.all', message: 'All' })
                : getStatusLabel(st, locale)}
            </button>
          ))}
        </div>
        <button type="button" className="button button--sm button--secondary" onClick={handleExportSnapshot}>
          <Translate id="sreDev.dash.exportJsonBtn">Export Baseline JSON</Translate>
        </button>
      </div>

      {/* Core Modules Table */}
      <div className="sre-table-wrap">
        <table className="sre-table">
          <thead>
            <tr>
              <th><Translate id="sreDev.learning.colModule">Module</Translate></th>
              <th><Translate id="sreDev.dash.colTrack">Track</Translate></th>
              <th><Translate id="sreDev.dash.colTrackAStatus">Track A Status</Translate></th>
              <th><Translate id="sreDev.dash.colTrackBStatus">Track B Ext Status</Translate></th>
              <th><Translate id="sreDev.learning.colTargetCap">Target Capability</Translate></th>
              <th>
                <Translate id="sreDev.dash.colRecordedEvidence" values={{ date: BASELINE_DATE }}>
                  {'Recorded Evidence & Caveat ({date})'}
                </Translate>
              </th>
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
                <td><code>{getCapabilityLabel(mod.targetCapability, locale)}</code></td>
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
          <h3><Translate id="sreDev.dash.m2BreakdownTitle">Active Module 2 Breakdown (Track A vs Track B)</Translate></h3>
          <ul className="sre-compact-list">
            {m2Details.map((item) => (
              <li key={item.topic}>
                <div className="sre-list-head">
                  <strong>{item.topic}</strong>
                  <StatusBadge status={item.status} />
                </div>
                <div className="sre-mini-meta">
                  <span>{getClassificationLabel(item.classification, locale)}</span> ·{' '}
                  <Translate id="sreDev.dash.targetLabel">Target:</Translate>{' '}
                  <code>{getCapabilityLabel(item.targetCapability, locale)}</code> ·{' '}
                  <Translate id="sreDev.dash.activityLabel">Activity:</Translate>{' '}
                  {item.activityLevel.length > 0
                    ? item.activityLevel.join(', ')
                    : translate({ id: 'sreDev.dash.noneRecorded', message: 'None recorded' })}
                </div>
              </li>
            ))}
          </ul>
        </div>

        <div className="sre-card">
          <h3><Translate id="sreDev.nextActions.closureSeqTitle">Module 2 Closure Sequence -&gt; Gate R0</Translate></h3>
          <ol className="sre-ordered-list">
            {closureSequence.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
          <div className="sre-card-links">
            <Link className="button button--sm button--primary" to="/foundations/module-02">
              <Translate id="sreDev.btn.openModule2">Open Module 2</Translate>
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/career-readiness">
              <Translate id="sreDev.dash.btnCareerGates">Career Evidence Gates</Translate>
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/platform-and-sre">
              <Translate id="sreDev.dash.btnPlatformMap">Platform &amp; SRE Map</Translate>
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/ai-engineering">
              <Translate id="sreDev.dash.btnAiEng">AI-Era Engineering</Translate>
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/cloud-security-finops">
              <Translate id="sreDev.dash.btnSecFinops">Cloud Sec &amp; FinOps</Translate>
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/ai-infrastructure">
              <Translate id="sreDev.dash.btnAiInfra">AI Infra (Post-M7)</Translate>
            </Link>
          </div>
        </div>
      </div>

      {/* Automated Progress Ledger: HiveBox, Capstone & Readiness Gates */}
      <div className="sre-card">
        <div className="sre-list-head">
          <div className="sre-card-label">
            <Translate
              id="sreDev.dash.ledgerTitle"
              values={{ file: <code>static/data/progress.json</code> }}
            >
              {'Automated Progress Tracker ({file} — HiveBox P1–P7, Capstone & Gates R0–R5)'}
            </Translate>
          </div>
          <a href={progressJsonUrl} target="_blank" rel="noopener noreferrer">
            <Translate id="sreDev.dash.openJsonSource">Open Sanitized JSON Source</Translate>
          </a>
        </div>
        <p className="sre-mini-meta">
          <Translate id="sreDev.dash.separationNote">
            Official Roadmap percentage strictly tracks official Sections (Reviewed/Completed / 51), while Studied % tracks material watched/read separately. SRE Dev Extension (Track B) progress and HiveBox repository governance notes are tracked independently.
          </Translate>
        </p>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th><Translate id="sreDev.history.colItemId">Item ID</Translate></th>
                <th><Translate id="sreDev.dash.colMilestone">Milestone / Gate</Translate></th>
                <th><Translate id="sreDev.dash.colScope">Scope</Translate></th>
                <th><Translate id="sreDev.learning.colStatus">Status</Translate></th>
                <th><Translate id="sreDev.dash.colEvidenceDate">Evidence &amp; Completion Date</Translate></th>
                <th><Translate id="sreDev.history.colNotes">Notes</Translate></th>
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
                  <td><code>{getExperienceScopeLabel(item.experience_scope, locale)}</code></td>
                  <td><StatusBadge status={item.status} /></td>
                  <td>
                    {item.evidence_urls.length > 0 ? (
                      item.evidence_urls.map((url, idx) => (
                        <div key={url}>
                          <a href={url} target="_blank" rel="noopener noreferrer">
                            <Translate id="sreDev.dash.evidenceNum" values={{ num: idx + 1 }}>
                              {'Evidence #{num}'}
                            </Translate>
                          </a>
                        </div>
                      ))
                    ) : (
                      <span className="sre-caveat">
                        <Translate id="sreDev.dash.noneYet">None yet</Translate>
                      </span>
                    )}
                    {item.completion_date && (
                      <div className="sre-mini-meta">
                        <Translate id="sreDev.dash.completedOn" values={{ date: item.completion_date }}>
                          {'Completed: {date}'}
                        </Translate>
                      </div>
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
        <div className="sre-card-label">
          <Translate id="sreDev.dash.auditHistoryTitle">
            Audit History Log (Append-Only · Zero Unverified Completions)
          </Translate>
        </div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th><Translate id="sreDev.history.colTimestamp">Timestamp</Translate></th>
                <th><Translate id="sreDev.history.colItemId">Item ID</Translate></th>
                <th><Translate id="sreDev.history.colTransition">Transition</Translate></th>
                <th><Translate id="sreDev.history.colEvidence">Evidence</Translate></th>
                <th><Translate id="sreDev.history.colSourceActor">Source / Actor</Translate></th>
                <th><Translate id="sreDev.history.colNotes">Notes</Translate></th>
              </tr>
            </thead>
            <tbody>
              {recentHistory.map((entry) => (
                <tr key={entry.entry_id}>
                  <td><code>{entry.timestamp}</code></td>
                  <td><code>{entry.item_id}</code></td>
                  <td>
                    <code>
                      {entry.previous_status
                        ? getStatusLabel(entry.previous_status, locale)
                        : translate({ id: 'sreDev.history.none', message: 'None' })}
                    </code>{' '}
                    -&gt; <StatusBadge status={entry.new_status} />
                  </td>
                  <td>
                    {entry.evidence_url ? (
                      <a href={entry.evidence_url} target="_blank" rel="noopener noreferrer">
                        <Translate id="sreDev.history.proofLinkFull">Proof Link</Translate>
                      </a>
                    ) : (
                      <span className="sre-caveat">
                        <Translate id="sreDev.history.na">N/A</Translate>
                      </span>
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
        <div className="sre-card-label">
          <Translate id="sreDev.dash.sprintLedgerTitle">
            P0 / P1-A / P1-B / P2 Site Delivery Ledger (Docs Complete != Learner Complete)
          </Translate>
        </div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th><Translate id="sreDev.dash.colSprintPhase">Phase</Translate></th>
                <th><Translate id="sreDev.dash.colDelivered">Delivered Architecture &amp; Content</Translate></th>
                <th><Translate id="sreDev.dash.colWebsiteStatus">Website Status</Translate></th>
                <th><Translate id="sreDev.dash.colLearnerStatus">Learner Status (Unchanged)</Translate></th>
                <th><Translate id="sreDev.dash.colEvidenceRoute">Evidence Route</Translate></th>
              </tr>
            </thead>
            <tbody>
              {sprintClosure.map((item) => (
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
