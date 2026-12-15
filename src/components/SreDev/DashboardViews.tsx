import React, { useMemo, useState } from 'react';
import Link from '@docusaurus/Link';
import Translate, { translate } from '@docusaurus/Translate';
import useBaseUrl from '@docusaurus/useBaseUrl';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {
  BASELINE_DATE,
  getCapabilityLabel,
  getCareerSequenceDirective,
  getClassificationLabel,
  getCoreModuleProgress,
  getEffortHoursBreakdown,
  getHiveboxEngineeringSpecs,
  getModule2ClosureSequence,
  getModule2DetailedStatus,
  getStatusLabel,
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
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const metrics = useMemo(() => computeDashboardMetrics(), []);
  const progressJsonUrl = useBaseUrl('/data/progress.json');

  const coreModules = useMemo(() => getCoreModuleProgress(locale), [locale]);
  const m2Details = useMemo(() => getModule2DetailedStatus(locale), [locale]);
  const effortRows = useMemo(() => getEffortHoursBreakdown(locale), [locale]);

  const filteredModules = useMemo(() => {
    if (filter === 'All') return coreModules;
    return coreModules.filter((m) => m.status === filter);
  }, [coreModules, filter]);

  const filteredM2 = useMemo(() => {
    if (filter === 'All') return m2Details;
    return m2Details.filter((m) => m.status === filter);
  }, [m2Details, filter]);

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
          <Translate
            id="sreDev.learning.banner"
            values={{
              workflow: (
                <strong>
                  <Translate id="sreDev.learning.workflowTitle">
                    Personal Learning Workflow (Study → Adaptive Section Assessment → Review → Interview → Lab → HiveBox):
                  </Translate>
                </strong>
              ),
              officialRatio: (
                <strong>
                  <Translate id="sreDev.learning.officialRatio">
                    Reviewed/Completed official Sections / 51
                  </Translate>
                </strong>
              ),
              studiedTag: <code>Studied</code>,
            }}
          >
            {
              '{workflow} Official Roadmap percentage counts {officialRatio} (while {studiedTag} tracks watched/read coverage separately). Explicit confirmation in ChatGPT updates learning progress with zero mandatory URLs or external evidence.'
            }
          </Translate>
        </div>
        <div className="sre-banner-meta">
          <span>
            <Translate id="sreDev.learning.activeStage">Active Stage:</Translate>{' '}
            <strong>{PROGRESS_LEDGER.experience_summary.learning_stage}</strong>
          </span>
          <span>
            <Translate id="sreDev.learning.liveOpsExp">Live Ops Experience:</Translate>{' '}
            <strong>
              <Translate
                id="sreDev.learning.yearsCount"
                values={{ years: PROGRESS_LEDGER.experience_summary.operational_experience_years }}
              >
                {'{years} years'}
              </Translate>
            </strong>
          </span>
          <a href={progressJsonUrl} target="_blank" rel="noopener noreferrer">
            <code>progress.json</code>
          </a>
        </div>
      </div>

      <div className="sre-grid-4">
        <div className="sre-card">
          <div className="sre-card-label">
            <Translate id="sreDev.learning.cardRoadmapLabel">Dynamic DevOps Roadmap (M1–M7)</Translate>
          </div>
          <div className="sre-card-value">
            <Translate
              id="sreDev.learning.reviewedSectionsValue"
              values={{
                completed: metrics.overallRoadmapSummary.completed,
                total: metrics.overallRoadmapSummary.total,
              }}
            >
              {'{completed}/{total} Reviewed Sections'}
            </Translate>
          </div>
          <ProgressBarCard
            label={translate({ id: 'sreDev.learning.overallBarLabel', message: 'Overall Roadmap' })}
            strictPct={metrics.overallRoadmapSummary.strictPct}
            weightedPct={metrics.overallRoadmapSummary.studiedPct}
            detail={translate(
              {
                id: 'sreDev.learning.overallBarDetail',
                message: 'Studied: {studied}/{total} ({studiedPct}%) · Needs Review: {needsReview}',
              },
              {
                studied: metrics.overallRoadmapSummary.studied,
                total: metrics.overallRoadmapSummary.total,
                studiedPct: metrics.overallRoadmapSummary.studiedPct,
                needsReview: metrics.overallRoadmapSummary.needsReview,
              },
            )}
          />
        </div>

        <div className="sre-card">
          <div className="sre-card-label">
            <Translate id="sreDev.learning.cardM2Label">Module 2 Breakdown (8 Official Sections)</Translate>
          </div>
          <div className="sre-card-value">
            <Translate
              id="sreDev.learning.m2SectionsValue"
              values={{
                completed: metrics.module2Summary.completed,
                total: metrics.module2Summary.total,
              }}
            >
              {'{completed}/{total} Sections Reviewed'}
            </Translate>
          </div>
          <ProgressBarCard
            label={translate({ id: 'sreDev.learning.m2BarLabel', message: 'Module 2' })}
            strictPct={metrics.module2Summary.strictPct}
            weightedPct={metrics.module2Summary.studiedPct}
            detail={translate(
              {
                id: 'sreDev.learning.m2BarDetail',
                message: 'Studied: {studied}/{total} · Subtopics: {subChecked}/{subTotal} · In Progress: {inProgress}',
              },
              {
                studied: metrics.module2Summary.studied,
                total: metrics.module2Summary.total,
                subChecked: metrics.module2Breakdown.subtopicCoverage.checked,
                subTotal: metrics.module2Breakdown.subtopicCoverage.total,
                inProgress: metrics.module2Summary.inProgress,
              },
            )}
          />
        </div>

        <div className="sre-card">
          <div className="sre-card-label">
            <Translate id="sreDev.learning.cardExtLabel">SRE Dev Extension (Track B)</Translate>
          </div>
          <div className="sre-card-value">
            <Translate
              id="sreDev.learning.extValue"
              values={{
                completed: metrics.extensionSummary.completed,
                total: metrics.extensionSummary.total,
              }}
            >
              {'{completed}/{total} Extension Reviewed'}
            </Translate>
          </div>
          <ProgressBarCard
            label={translate({ id: 'sreDev.learning.extBarLabel', message: 'Extension Track' })}
            strictPct={metrics.extensionSummary.strictPct}
            weightedPct={metrics.supportingSummary.strictPct}
            detail={translate(
              {
                id: 'sreDev.learning.extBarDetail',
                message: 'Studied: {studied}/{total} · Labs Closed: {labsDone}/{labsTotal}',
              },
              {
                studied: metrics.extensionSummary.studied,
                total: metrics.extensionSummary.total,
                labsDone: metrics.supportingSummary.completed,
                labsTotal: metrics.supportingSummary.total,
              },
            )}
          />
        </div>

        <div className="sre-card">
          <div className="sre-card-label">
            <Translate id="sreDev.learning.cardMilestoneLabel">Exact Next Study Milestone</Translate>
          </div>
          <div className="sre-card-value">
            <Translate id="sreDev.learning.cardMilestoneValue">
              Python Libs Integrated Recall Lab
            </Translate>
          </div>
          <p className="sre-card-note">
            <Translate id="sreDev.learning.cardMilestoneNote">
              Active checkpoint: Module 2 → Python DevOps Libraries Integrated Practical Recall Lab (theoretical coursework already Completed). Then complete Adaptive Section Assessments + Quiz + Interview to close Module 2.
            </Translate>
          </p>
        </div>
      </div>

      <div className="sre-card">
        <div className="sre-card-label">
          <Translate id="sreDev.assessmentPolicy.title">
            Adaptive Section Assessment Policy (100% Topic Coverage · ≥ 90% Review Gate)
          </Translate>
        </div>
        <p className="sre-mini-meta" style={{ marginBottom: '0.5rem' }}>
          <Translate id="sreDev.assessmentPolicy.intro">
            Question counts scale dynamically to cover every official section topic via a coverage matrix (Small: 10–12 · Medium: 15–20 · Large: 20–30 · Dense/Complex: 30–40+ questions). Delivered interactively section-by-section with no answer keys exposed before submission.
          </Translate>
        </p>
        <ul className="sre-compact-list">
          <li>
            <strong>
              <Translate id="sreDev.assessmentPolicy.r1Title">
                ≥ 90% + 0 Critical Gaps + Full Topic Coverage + Mistakes Explained:
              </Translate>
            </strong>{' '}
            <Translate id="sreDev.assessmentPolicy.r1Body">Eligible for</Translate> <code>Reviewed</code>.
          </li>
          <li>
            <strong><Translate id="sreDev.assessmentPolicy.r2Title">80%–89%:</Translate></strong>{' '}
            <Translate id="sreDev.assessmentPolicy.r2Body">Targeted remediation and reassessment required before</Translate> <code>Reviewed</code>.
          </li>
          <li>
            <strong><Translate id="sreDev.assessmentPolicy.r3Title">&lt; 80%:</Translate></strong>{' '}
            <Translate id="sreDev.assessmentPolicy.r3Body">Concept review of weak topics required prior to another assessment.</Translate>
          </li>
          <li>
            <strong><Translate id="sreDev.assessmentPolicy.r4Title">Practical Separation:</Translate></strong>{' '}
            <Translate id="sreDev.assessmentPolicy.r4Body">Passing a theoretical assessment never replaces practical verification or HiveBox gates.</Translate>
          </li>
        </ul>
      </div>

      <div className="sre-toolbar">
        <div
          className="sre-filter-group"
          role="group"
          aria-label={translate({
            id: 'sreDev.learning.filterAria',
            message: 'Filter learning items by status',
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
      </div>

      <div className="sre-card">
        <div className="sre-card-label">
          <Translate id="sreDev.learning.coreTableTitle" values={{ date: BASELINE_DATE }}>
            {'Core Modules 1–7 Progress & Weighted Coverage ({date})'}
          </Translate>
        </div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th><Translate id="sreDev.learning.colModule">Module</Translate></th>
                <th><Translate id="sreDev.learning.colTrackA">Track A</Translate></th>
                <th><Translate id="sreDev.learning.colTrackB">Track B Ext</Translate></th>
                <th><Translate id="sreDev.learning.colCoverage">Coverage</Translate></th>
                <th><Translate id="sreDev.learning.colEvidenceCaveat">Evidence &amp; Caveat</Translate></th>
                <th><Translate id="sreDev.learning.colNextAction">Next Action</Translate></th>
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
                    <td>
                      <strong>{pct}%</strong>{' '}
                      <span className="sre-mini-meta">
                        ({bd ? `${bd.sectionSummary.completed}/${bd.sectionSummary.total}` : '0/0'})
                      </span>
                    </td>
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
        <div className="sre-card-label">
          <Translate id="sreDev.learning.m2TableTitle">
            Active Module 2 Requirements — Study vs Practice Granular Ledger
          </Translate>
        </div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th><Translate id="sreDev.learning.colReq">Requirement</Translate></th>
                <th><Translate id="sreDev.learning.colClass">Classification</Translate></th>
                <th><Translate id="sreDev.learning.colStatus">Status</Translate></th>
                <th><Translate id="sreDev.learning.colTargetCap">Target Capability</Translate></th>
                <th><Translate id="sreDev.learning.colGap">Evidence or Remaining Gap</Translate></th>
              </tr>
            </thead>
            <tbody>
              {filteredM2.map((item) => (
                <tr key={item.topic}>
                  <td><strong>{item.topic}</strong></td>
                  <td><code>{getClassificationLabel(item.classification, locale)}</code></td>
                  <td><StatusBadge status={item.status} /></td>
                  <td><code>{getCapabilityLabel(item.targetCapability, locale)}</code></td>
                  <td className="sre-caveat">{item.evidenceOrGap}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="sre-card">
        <div className="sre-card-label">
          <Translate id="sreDev.learning.effortTableTitle">
            Estimated Realistic Effort Breakdown (Study + Practice + Projects + Audits)
          </Translate>
        </div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th><Translate id="sreDev.learning.effortColModule">Module</Translate></th>
                <th><Translate id="sreDev.learning.effortColStudy">Study</Translate></th>
                <th><Translate id="sreDev.learning.effortColLabs">Labs</Translate></th>
                <th><Translate id="sreDev.learning.effortColProject">Project</Translate></th>
                <th><Translate id="sreDev.learning.effortColDebug">Debug &amp; Quiz</Translate></th>
                <th><Translate id="sreDev.learning.effortColReview">Review &amp; ADRs</Translate></th>
                <th><Translate id="sreDev.learning.effortColRange">Realistic Range</Translate></th>
              </tr>
            </thead>
            <tbody>
              {effortRows.map((row) => (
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
            <Translate
              id="sreDev.learning.historyLogged"
              values={{ count: moduleHistory.length }}
            >
              {'Module history entries logged: {count}. Full append-only ledger lives in Overview.'}
            </Translate>
          </p>
        )}
      </div>
    </div>
  );
};

export const HiveBoxDashboardView: React.FC = () => {
  const [filter, setFilter] = useState<'All' | ProgressStatus>('All');
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const metrics = useMemo(() => computeDashboardMetrics(), []);
  const specs = useMemo(() => getHiveboxEngineeringSpecs(locale), [locale]);

  const filteredSpecs = useMemo(() => {
    if (filter === 'All') return specs;
    return specs.filter((p) => p.status === filter);
  }, [specs, filter]);

  const hiveboxHistory = useMemo(
    () => [...PROGRESS_LEDGER.history].reverse().filter((h) => h.item_id.startsWith('hivebox-')),
    [],
  );

  const p1Status = metrics.hiveboxItems.find((i) => i.id === 'hivebox-phase-1')?.status ?? 'Completed';
  const p1GovStatus =
    metrics.hiveboxItems.find((i) => i.id === 'hivebox-phase-1')?.governance_note?.status ?? 'Needs Review';

  return (
    <div className="sre-dash">
      <DashboardTabs active="hivebox" />

      <div className="sre-banner-standard">
        <div>
          <Translate
            id="sreDev.hiveboxView.banner"
            values={{
              title: (
                <strong>
                  <Translate id="sreDev.hiveboxView.bannerTitle">HiveBox Engineering Scope Guardrail:</Translate>
                </strong>
              ),
              cliBold: (
                <strong>
                  <Translate id="sreDev.hiveboxView.bannerCli">containerized CLI v0.0.1</Translate>
                </strong>
              ),
            }}
          >
            {
              '{title} Phase 2 is strictly a {cliBold} (not a REST API). Phases 3–7 add REST API, Kubernetes telemetry, Terraform + Valkey/S3, GitOps + SLOs, and standalone Capstone transition sequentially.'
            }
          </Translate>
        </div>
        <div className="sre-banner-meta">
          <span>
            <Translate id="sreDev.hiveboxView.targetRepo">Target Repo:</Translate>{' '}
            <a href="https://github.com/yossefbelal1/Hivebox" target="_blank" rel="noopener noreferrer">
              <code>yossefbelal1/Hivebox</code>
            </a>
          </span>
          <span>
            <Translate id="sreDev.hiveboxView.officialSpec">Official Spec:</Translate>{' '}
            <Link to="/projects/hivebox">
              <Translate id="sreDev.hiveboxView.openGuide">Open Official HiveBox Guide</Translate>
            </Link>
          </span>
        </div>
      </div>

      <div className="sre-grid-4">
        <div className="sre-card">
          <div className="sre-card-label">
            <Translate id="sreDev.hiveboxView.cardPhasesLabel">HiveBox Phases Completed</Translate>
          </div>
          <div className="sre-card-value">
            <Translate
              id="sreDev.hiveboxView.cardPhasesValue"
              values={{
                completed: metrics.hiveboxSummary.completed,
                total: metrics.hiveboxSummary.total,
              }}
            >
              {'{completed}/{total} Phases'}
            </Translate>
          </div>
          <ProgressBarCard
            label={translate({ id: 'sreDev.hiveboxView.barLabel', message: 'HiveBox P1–P7' })}
            strictPct={metrics.hiveboxSummary.strictPct}
            weightedPct={metrics.hiveboxSummary.weightedPct}
            detail={translate(
              {
                id: 'sreDev.hiveboxView.barDetail',
                message: 'Needs Review: {needsReview} · Completed: {completed} · Not Started: {notStarted}',
              },
              {
                needsReview: metrics.hiveboxSummary.needsReview,
                completed: metrics.hiveboxSummary.completed,
                notStarted: metrics.hiveboxSummary.notStarted,
              },
            )}
          />
        </div>

        <div className="sre-card">
          <div className="sre-card-label">
            <Translate id="sreDev.hiveboxView.cardP1Label">Phase 1 Completion &amp; Governance</Translate>
          </div>
          <div className="sre-card-value">
            <Translate
              id="sreDev.hiveboxView.cardP1Value"
              values={{ status: getStatusLabel(p1Status, locale) }}
            >
              {'Phase 1 {status}'}
            </Translate>
          </div>
          <StatusBadge status={p1Status} />
          <p className="sre-card-note">
            <Translate
              id="sreDev.hiveboxView.cardP1Note"
              values={{
                govStatus: getStatusLabel(p1GovStatus, locale),
                forkFlag: <code>fork: false</code>,
              }}
            >
              {
                'PRs #25/#27, Kanban board & branch protection completed. Separate Governance Note ({govStatus}): {forkFlag}.'
              }
            </Translate>
          </p>
        </div>

        <div className="sre-card">
          <div className="sre-card-label">
            <Translate id="sreDev.hiveboxView.cardP2Label">Phase 2 Deliverable</Translate>
          </div>
          <div className="sre-card-value">CLI v0.0.1</div>
          <StatusBadge status="Completed" />
          <p className="sre-card-note">
            <Translate id="sreDev.hiveboxView.cardP2Note">
              Docker 29.9.3 build &amp; container run verified via PR #6 on RHEL 9.8.
            </Translate>
          </p>
        </div>

        <div className="sre-card">
          <div className="sre-card-label">
            <Translate id="sreDev.hiveboxView.cardP3Label">Next HiveBox Build</Translate>
          </div>
          <div className="sre-card-value">
            <Translate id="sreDev.hiveboxView.cardP3Value">Phase 3: FastAPI REST + CI</Translate>
          </div>
          <StatusBadge status="Not Started" />
          <p className="sre-card-note">
            <Translate id="sreDev.hiveboxView.cardP3Note">
              Starts only after Module 2 + Gate R0 closure: /version, /temperature, pytest, gitleaks, Trivy.
            </Translate>
          </p>
        </div>
      </div>

      <div className="sre-card">
        <div className="sre-card-label">
          <Translate id="sreDev.assessmentPolicy.title">
            Adaptive Section Assessment Policy (100% Topic Coverage · ≥ 90% Review Gate)
          </Translate>
        </div>
        <p className="sre-mini-meta" style={{ marginBottom: '0.5rem' }}>
          <Translate id="sreDev.assessmentPolicy.intro">
            Question counts scale dynamically to cover every official section topic via a coverage matrix (Small: 10–12 · Medium: 15–20 · Large: 20–30 · Dense/Complex: 30–40+ questions). Delivered interactively section-by-section with no answer keys exposed before submission.
          </Translate>
        </p>
        <ul className="sre-compact-list">
          <li>
            <strong>
              <Translate id="sreDev.assessmentPolicy.r1Title">
                ≥ 90% + 0 Critical Gaps + Full Topic Coverage + Mistakes Explained:
              </Translate>
            </strong>{' '}
            <Translate id="sreDev.assessmentPolicy.r1Body">Eligible for</Translate> <code>Reviewed</code>.
          </li>
          <li>
            <strong><Translate id="sreDev.assessmentPolicy.r2Title">80%–89%:</Translate></strong>{' '}
            <Translate id="sreDev.assessmentPolicy.r2Body">Targeted remediation and reassessment required before</Translate> <code>Reviewed</code>.
          </li>
          <li>
            <strong><Translate id="sreDev.assessmentPolicy.r3Title">&lt; 80%:</Translate></strong>{' '}
            <Translate id="sreDev.assessmentPolicy.r3Body">Concept review of weak topics required prior to another assessment.</Translate>
          </li>
          <li>
            <strong><Translate id="sreDev.assessmentPolicy.r4Title">Practical Separation:</Translate></strong>{' '}
            <Translate id="sreDev.assessmentPolicy.r4Body">Passing a theoretical assessment never replaces practical verification or HiveBox gates.</Translate>
          </li>
        </ul>
      </div>

      <div className="sre-toolbar">
        <div
          className="sre-filter-group"
          role="group"
          aria-label={translate({
            id: 'sreDev.hiveboxView.filterAria',
            message: 'Filter HiveBox phases by status',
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
                <code>{spec.module}</code> · <code>{ledgerItem?.id ?? itemId}</code> ·{' '}
                <Translate id="sreDev.hiveboxExt.skillsLabel">Skills:</Translate> {spec.matchedSkills.join(' · ')}
              </div>
              <ul className="sre-compact-list" style={{ marginTop: '0.5rem' }}>
                <li>
                  <strong><Translate id="sreDev.hiveboxView.reqLabel">Requirements:</Translate></strong>{' '}
                  {spec.functionalRequirements.join(' ')}
                </li>
                <li>
                  <strong><Translate id="sreDev.hiveboxView.passCheckLabel">Pass Check:</Translate></strong>{' '}
                  {spec.passAndFailureTests.pass}
                </li>
                <li>
                  <strong><Translate id="sreDev.hiveboxView.failCheckLabel">Failure Check:</Translate></strong>{' '}
                  {spec.passAndFailureTests.fail}
                </li>
                <li>
                  <strong><Translate id="sreDev.hiveboxView.evidenceLabel">Evidence:</Translate></strong>{' '}
                  {spec.reviewableEvidence.join(' · ')}
                </li>
                <li className="sre-caveat">
                  <strong><Translate id="sreDev.hiveboxView.excludedLabel">Excluded Here:</Translate></strong>{' '}
                  {spec.excludedTools.join(', ')}
                </li>
              </ul>
            </div>
          );
        })}
      </div>

      <div className="sre-card">
        <div className="sre-card-label">
          <Translate id="sreDev.hiveboxView.historyTitle" values={{ count: hiveboxHistory.length }}>
            {'HiveBox History Trail ({count} Recorded Transitions)'}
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
                <th><Translate id="sreDev.history.colNotes">Notes</Translate></th>
              </tr>
            </thead>
            <tbody>
              {hiveboxHistory.map((h) => (
                <tr key={h.entry_id}>
                  <td><code>{h.timestamp}</code></td>
                  <td><code>{h.item_id}</code></td>
                  <td>
                    <code>{h.previous_status ? getStatusLabel(h.previous_status, locale) : translate({ id: 'sreDev.history.none', message: 'None' })}</code>{' '}
                    -&gt; <StatusBadge status={h.new_status} />
                  </td>
                  <td>
                    {h.evidence_url ? (
                      <a href={h.evidence_url} target="_blank" rel="noopener noreferrer">
                        <Translate id="sreDev.history.proofLink">Proof</Translate>
                      </a>
                    ) : (
                      <Translate id="sreDev.history.na">N/A</Translate>
                    )}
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
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const metrics = useMemo(() => computeDashboardMetrics(), []);
  const closureSequence = useMemo(() => getModule2ClosureSequence(locale), [locale]);
  const careerDirective = useMemo(() => getCareerSequenceDirective(locale), [locale]);

  return (
    <div className="sre-dash">
      <DashboardTabs active="next-actions" />

      <div className="sre-banner-standard">
        <div>
          <Translate
            id="sreDev.nextActions.banner"
            values={{
              execTitle: (
                <strong>
                  <Translate id="sreDev.nextActions.execTitle">Execution Discipline:</Translate>
                </strong>
              ),
              gateTarget: <strong>Module 2 -&gt; Gate R0</strong>,
              careerLabel: <Translate id="sreDev.nextActions.careerPathLabel">Career Path:</Translate>,
              directive: <code>{careerDirective}</code>,
            }}
          >
            {
              '{execTitle} Stay locked on closing {gateTarget} before touching Kubernetes, Terraform, Argo CD, or AI Infrastructure. {careerLabel} {directive}.'
            }
          </Translate>
        </div>
        <div className="sre-banner-meta">
          <span>
            <Translate id="sreDev.nextActions.metaOverall">Overall Roadmap:</Translate>{' '}
            <strong>{metrics.overallRoadmapSummary.strictPct}%</strong>
          </span>
          <span>
            <Translate id="sreDev.nextActions.metaM2">Module 2 Sections:</Translate>{' '}
            <strong>{metrics.module2Summary.strictPct}%</strong>
          </span>
          <span>
            <Translate id="sreDev.nextActions.metaHivebox">HiveBox Progress:</Translate>{' '}
            <strong>{metrics.hiveboxSummary.strictPct}%</strong>
          </span>
          <span>
            <Translate id="sreDev.nextActions.metaGates">Gates Unlocked:</Translate>{' '}
            <strong>{metrics.gateSummary.strictPct}%</strong>
          </span>
        </div>
      </div>

      <div className="sre-split-2">
        <div className="sre-card">
          <h3><Translate id="sreDev.nextActions.studyNowTitle">Study Right Now (Theory &amp; Concept Gaps)</Translate></h3>
          <p className="sre-mini-meta">
            <Translate id="sreDev.nextActions.studyNowDesc" values={{ file: <code>progress.json</code> }}>
              {'Core concepts that are currently In Progress or Needs Review in {file}:'}
            </Translate>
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
          <h3><Translate id="sreDev.nextActions.practiceNowTitle">Practice &amp; Apply Right Now (Hands-On Labs)</Translate></h3>
          <p className="sre-mini-meta">
            <Translate id="sreDev.nextActions.practiceNowDesc">
              Required hands-on deliverables to turn watched material into verifiable operational proof:
            </Translate>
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
          <h3><Translate id="sreDev.nextActions.closureSeqTitle">Ordered Closure Sequence -&gt; Gate R0</Translate></h3>
          <ol className="sre-ordered-list">
            {closureSequence.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
        </div>

        <div className="sre-card">
          <h3><Translate id="sreDev.nextActions.queuedTitle">Next Milestones Queued Behind Closure</Translate></h3>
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
              <Translate id="sreDev.btn.openModule2">Open Module 2</Translate>
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/career-readiness">
              <Translate id="sreDev.nextActions.btnReviewR0">Review Gate R0 Spec</Translate>
            </Link>
            <Link className="button button--sm button--secondary" to="/sre-dev/deployment-automation">
              <Translate id="sreDev.nextActions.btnChatGptSetup">ChatGPT Auto-Update Setup</Translate>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};
