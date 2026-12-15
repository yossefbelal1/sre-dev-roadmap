import React, { useEffect, useMemo, useState } from 'react';
import Link from '@docusaurus/Link';
import Translate, { translate } from '@docusaurus/Translate';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import { getLedgerItem } from '../../data/progressLedger';
import { computeModuleBreakdown } from '../../data/progressMetrics';
import { getStatusLabel } from '../../data/sreDevData';
import { StatusBadge } from '../SreDev/Badges';

export interface ModuleOverviewPanelProps {
  moduleNum: number;
  objectives: string[];
  focusAreasText: string;
}

export const ModuleOverviewPanel: React.FC<ModuleOverviewPanelProps> = ({
  moduleNum,
  objectives,
  focusAreasText,
}) => {
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const breakdown = useMemo(() => computeModuleBreakdown(moduleNum), [moduleNum]);
  const {
    sectionSummary,
    subtopicCoverage,
    extensionSummary,
    status,
    quizItem,
    interviewItem,
    officialPracticalLabs,
    hiveboxItem,
    governanceNote,
    allGatesCompleted,
  } = breakdown;

  return (
    <section
      className="rm-mod-overview"
      aria-label={translate({ id: 'roadmap.module.overviewAria', message: 'Module {num} Overview' }, { num: moduleNum })}
    >
      <div className="rm-mod-overview__top">
        <div>
          <span className="rm-eyebrow">
            <Translate id="roadmap.module.eyebrow">A. Module Overview &amp; Learning Workflow</Translate>
          </span>
          <div className="rm-mod-overview__headline">
            <h3 className="rm-mod-overview__title">
              <Translate
                id="roadmap.module.progressHeadline"
                values={{
                  num: moduleNum,
                  pct: sectionSummary.strictPct,
                  completed: sectionSummary.completed,
                  total: sectionSummary.total,
                  studied: sectionSummary.studied,
                }}
              >
                {'Module {num} Official Progress: {pct}% ({completed}/{total} Reviewed · {studied}/{total} Studied)'}
              </Translate>
            </h3>
            <StatusBadge status={status} />
          </div>
          <p className="rm-mod-overview__note">
            <Translate
              id="roadmap.module.workflowNote"
              values={{
                workflowChain: (
                  <strong>
                    <Translate id="roadmap.module.workflowChain">
                      Study → Adaptive Section Assessment → Review → Interview → Practical Lab → HiveBox
                    </Translate>
                  </strong>
                ),
                secRange: `${moduleNum}.1–${moduleNum}.${sectionSummary.total}`,
                extRange: `${extensionSummary.completed}/${extensionSummary.total}`,
              }}
            >
              {
                'Workflow: {workflowChain}. Official percentage counts reviewed/completed official Sections ({secRange}) separately from SRE Dev Extension ({extRange}).'
              }
            </Translate>
            {subtopicCoverage.total > 0 && (
              <>
                {' '}
                <Translate
                  id="roadmap.module.subtopicNote"
                  values={{
                    ratio: (
                      <strong>
                        {subtopicCoverage.checked}/{subtopicCoverage.total}
                      </strong>
                    ),
                  }}
                >
                  {'Subtopic Coverage ({ratio} checked) reflects studied tracker checkboxes only — not independent review or mastery.'}
                </Translate>
              </>
            )}
          </p>
        </div>
      </div>

      <div className="rm-bar-track">
        <div
          className="rm-bar-fill"
          style={{ width: `${sectionSummary.strictPct > 0 ? sectionSummary.strictPct : 0}%` }}
        />
      </div>

      <div className="rm-mod-overview__grid">
        <div className="rm-subbox">
          <h3><Translate id="roadmap.module.objectivesTitle">Learning Objectives</Translate></h3>
          <ul>
            {objectives.map((obj) => (
              <li key={obj}>{obj}</li>
            ))}
          </ul>
          <div className="rm-focus-pill">
            <strong><Translate id="roadmap.module.focusAreasLabel">Official Focus Areas:</Translate></strong>{' '}
            {focusAreasText}
          </div>
        </div>

        <div className="rm-subbox">
          <h3><Translate id="roadmap.module.gatesTitle">Module Learning Workflow &amp; Gates</Translate></h3>
          <ul className="rm-gates-list">
            {subtopicCoverage.total > 0 && (
              <li>
                <span>
                  <Translate
                    id="roadmap.module.gate0"
                    values={{ checked: subtopicCoverage.checked, total: subtopicCoverage.total }}
                  >
                    {'0. Subtopic Tracker Coverage ({checked}/{total})'}
                  </Translate>
                </span>
                <StatusBadge status="Studied" />
              </li>
            )}
            <li>
              <span>
                <Translate
                  id="roadmap.module.gate1"
                  values={{
                    completed: sectionSummary.completed,
                    total: sectionSummary.total,
                    studied: sectionSummary.studied,
                  }}
                >
                  {'1. Official Sections Reviewed ({completed}/{total} Reviewed · {studied}/{total} Studied)'}
                </Translate>
              </span>
              <StatusBadge
                status={
                  sectionSummary.completed === sectionSummary.total && sectionSummary.total > 0
                    ? 'Reviewed'
                    : sectionSummary.studied > 0 || sectionSummary.inProgress > 0
                      ? 'In Progress'
                      : 'Not Started'
                }
              />
            </li>
            <li>
              <span>
                <Translate
                  id="roadmap.module.gate2"
                  values={{
                    completed: extensionSummary.completed,
                    total: extensionSummary.total,
                  }}
                >
                  {'2. SRE Dev Extension Track B — Independent ({completed}/{total})'}
                </Translate>
              </span>
              <StatusBadge
                status={
                  extensionSummary.total === 0
                    ? 'Not Applicable'
                    : extensionSummary.completed === extensionSummary.total
                      ? 'Reviewed'
                      : extensionSummary.needsReview > 0
                        ? 'Needs Review'
                        : extensionSummary.studied > 0 || extensionSummary.inProgress > 0
                          ? 'In Progress'
                          : 'Not Started'
                }
              />
            </li>
            <li>
              <span>
                <Translate id="roadmap.module.gate3" values={{ num: moduleNum }}>
                  {'3. Module {num} Quiz'}
                </Translate>
              </span>
              <StatusBadge status={quizItem ? quizItem.status : 'Not Applicable'} />
            </li>
            {interviewItem && (
              <li>
                <span><Translate id="roadmap.module.gate4">4. Interview Questions</Translate></span>
                <StatusBadge status={interviewItem.status} />
              </li>
            )}
            <li>
              <span>
                <Translate
                  id="roadmap.module.gate5"
                  values={{
                    done: officialPracticalLabs.filter((l) => l.status === 'Completed').length,
                    total: officialPracticalLabs.length,
                  }}
                >
                  {'5. Official Practical Labs ({done}/{total})'}
                </Translate>
              </span>
              <StatusBadge
                status={
                  officialPracticalLabs.length === 0
                    ? 'Not Applicable'
                    : officialPracticalLabs.every((l) => l.status === 'Completed')
                      ? 'Completed'
                      : officialPracticalLabs.some((l) => l.status === 'In Progress')
                        ? 'In Progress'
                        : officialPracticalLabs.some((l) => l.status === 'Needs Review')
                          ? 'Needs Review'
                          : 'Not Started'
                }
              />
            </li>
            {hiveboxItem && (
              <li>
                <span>
                  <Translate id="roadmap.module.gate6" values={{ num: moduleNum }}>
                    {'6. HiveBox Phase {num}'}
                  </Translate>
                </span>
                <StatusBadge status={hiveboxItem.status} />
              </li>
            )}
          </ul>
          {governanceNote && (
            <div className="rm-gov-note">
              <strong>
                <Translate
                  id="roadmap.module.govNoteLabel"
                  values={{ status: getStatusLabel(governanceNote.status, locale) }}
                >
                  {'Separate Repo Governance Note ({status}):'}
                </Translate>
              </strong>{' '}
              {governanceNote.note}
            </div>
          )}
          {!allGatesCompleted && (
            <div className="rm-gate-warning">
              <Translate
                id="roadmap.module.gateWarning"
                values={{ status: <strong>{getStatusLabel(status, locale)}</strong> }}
              >
                {
                  'Original Module stays {status} until Official Sections, Quiz, Interview, Official Practical Labs, and HiveBox gates are closed. Track B extension sections and labs remain tracked independently.'
                }
              </Translate>
            </div>
          )}
        </div>
      </div>
    </section>
  );
};

export interface SectionAccordionProps {
  sectionId: string;
  anchorId: string;
  title?: string;
  defaultOpen?: boolean;
  children: React.ReactNode;
}

export const SectionAccordion: React.FC<SectionAccordionProps> = ({
  sectionId,
  anchorId,
  title,
  defaultOpen = false,
  children,
}) => {
  const [open, setOpen] = useState<boolean>(defaultOpen);
  const { i18n } = useDocusaurusContext();
  const isAr = i18n.currentLocale === 'ar';
  const item = getLedgerItem(sectionId);
  const status = item?.status ?? 'Not Started';

  const childArray = React.Children.toArray(children);
  const firstChild = childArray[0];
  const hasMarkdownHeading =
    React.isValidElement(firstChild) &&
    typeof (firstChild.props as Record<string, unknown>)?.id === 'string' &&
    ((firstChild.props as Record<string, unknown>).id as string).toLowerCase() ===
      anchorId.toLowerCase();
  const headingNode = hasMarkdownHeading ? firstChild : null;
  const bodyChildren = hasMarkdownHeading ? childArray.slice(1) : children;

  useEffect(() => {
    const syncHash = () => {
      if (typeof window === 'undefined') return;
      const hash = window.location.hash.replace(/^#/, '').toLowerCase();
      if (!hash) return;
      const sectionNum = sectionId.replace(/^sec-/, '').replace('-', '');
      if (
        hash === anchorId.toLowerCase() ||
        hash.startsWith(`${sectionNum}-`) ||
        hash === sectionId.toLowerCase()
      ) {
        setOpen(true);
        requestAnimationFrame(() => {
          const el = document.getElementById(window.location.hash.replace(/^#/, ''));
          if (el) el.scrollIntoView({ block: 'start' });
        });
      }
    };
    syncHash();
    window.addEventListener('hashchange', syncHash);
    return () => window.removeEventListener('hashchange', syncHash);
  }, [anchorId, sectionId]);

  return (
    <section
      className={`rm-sec-card ${open ? 'rm-sec-card--open' : ''}`}
      data-section-id={sectionId}
    >
      <div
        className="rm-sec-header"
        onClick={(e) => {
          if ((e.target as HTMLElement).closest('a')) return;
          setOpen((prev) => !prev);
        }}
      >
        <button
          type="button"
          className="rm-sec-toggle-btn"
          aria-expanded={open}
          aria-controls={`${sectionId}-panel`}
          aria-label={translate({ id: 'roadmap.section.toggleAria', message: 'Toggle {title}' }, { title: title || anchorId })}
          onClick={(e) => {
            e.stopPropagation();
            setOpen((prev) => !prev);
          }}
        >
          <span className="rm-sec-chevron" aria-hidden="true">
            {open ? '▾' : isAr ? '◂' : '▸'}
          </span>
        </button>
        <div className="rm-sec-heading-slot">
          {headingNode ?? (
            <h2 id={anchorId} className="rm-sec-heading">
              {title}
            </h2>
          )}
        </div>
        <span className="rm-sec-status">
          <StatusBadge status={status} />
        </span>
      </div>

      <div
        id={`${sectionId}-panel`}
        className={`rm-sec-body ${open ? '' : 'rm-sec-body--collapsed'}`}
      >
        {bodyChildren}
        <div className="rm-sec-footer">
          <div
            className="rm-stage-pills"
            aria-label={translate({
              id: 'roadmap.section.stagesAria',
              message: 'Section 3-step learning stages',
            })}
          >
            <span className={`rm-stage-pill ${item?.study_stages?.studied ? 'rm-stage-pill--done' : ''}`}>
              {item?.study_stages?.studied ? '✓' : '○'}{' '}
              <Translate id="roadmap.section.stageStudied">1. Studied</Translate>
            </span>
            <span className={`rm-stage-pill ${item?.study_stages?.quiz_completed ? 'rm-stage-pill--done' : ''}`}>
              {item?.study_stages?.quiz_completed ? '✓' : '○'}{' '}
              <Translate id="roadmap.section.stageAssessment">2. Adaptive Assessment</Translate>
            </span>
            <span className={`rm-stage-pill ${item?.study_stages?.reviewed ? 'rm-stage-pill--done' : ''}`}>
              {item?.study_stages?.reviewed ? '✓' : '○'}{' '}
              <Translate id="roadmap.section.stageReviewed">3. Reviewed</Translate>
            </span>
            {item?.subtopic_coverage && (
              <span className="rm-stage-pill rm-stage-pill--done">
                ✓{' '}
                <Translate
                  id="roadmap.section.subtopicsPill"
                  values={{
                    checked: item.subtopic_coverage.checked,
                    total: item.subtopic_coverage.total,
                  }}
                >
                  {'Subtopics: {checked}/{total}'}
                </Translate>
              </span>
            )}
            {item?.assessment_metadata && (
              <span className="rm-stage-pill rm-stage-pill--done">
                <Translate
                  id="roadmap.section.scorePill"
                  values={{
                    score: item.assessment_metadata.score,
                    qCount: item.assessment_metadata.question_count,
                  }}
                >
                  {'Score: {score}% ({qCount}Q)'}
                </Translate>
              </span>
            )}
          </div>
          {item?.notes && <span className="rm-sec-note">{item.notes}</span>}
        </div>
      </div>
    </section>
  );
};

export interface ModuleGateSectionProps {
  kind: 'quiz' | 'interview' | 'hivebox';
  gateId: string;
  anchorId: string;
  title?: string;
  subtitle: string;
  children: React.ReactNode;
}

export const ModuleGateSection: React.FC<ModuleGateSectionProps> = ({
  kind,
  gateId,
  anchorId,
  title,
  subtitle,
  children,
}) => {
  const item = getLedgerItem(gateId);
  const status = item?.status ?? 'Not Started';

  const kickerLabel =
    kind === 'quiz'
      ? translate({ id: 'roadmap.gate.kickerQuiz', message: 'QUIZ GATE' })
      : kind === 'interview'
        ? translate({ id: 'roadmap.gate.kickerInterview', message: 'INTERVIEW GATE' })
        : translate({ id: 'roadmap.gate.kickerHivebox', message: 'HIVEBOX GATE' });

  const childArray = React.Children.toArray(children);
  const firstChild = childArray[0];
  const hasMarkdownHeading =
    React.isValidElement(firstChild) &&
    typeof (firstChild.props as Record<string, unknown>)?.id === 'string' &&
    ((firstChild.props as Record<string, unknown>).id as string).toLowerCase() ===
      anchorId.toLowerCase();
  const headingNode = hasMarkdownHeading ? firstChild : null;
  const bodyChildren = hasMarkdownHeading ? childArray.slice(1) : children;

  return (
    <section className={`rm-gate-card rm-gate-card--${kind}`} aria-labelledby={anchorId}>
      <div className="rm-gate-card__head">
        <div>
          <span className="rm-gate-kicker">{kickerLabel}</span>
          <div className="rm-gate-card__title-slot">
            {headingNode ?? (
              <h2 id={anchorId} className="rm-gate-card__title">
                {title}
              </h2>
            )}
          </div>
          <p className="rm-gate-card__sub">{subtitle}</p>
        </div>
        <div className="rm-gate-card__meta">
          <StatusBadge status={status} />
          <code>{gateId}</code>
        </div>
      </div>
      <div className="rm-gate-card__body">{bodyChildren}</div>
      {item?.notes && (
        <div className="rm-gate-card__foot">
          <strong><Translate id="roadmap.gate.recordedNote">Recorded Gate Note:</Translate></strong> {item.notes}
        </div>
      )}
    </section>
  );
};

export interface SupportingActivitiesDrawerProps {
  moduleNum: number;
  title: string;
  defaultOpen?: boolean;
  children: React.ReactNode;
}

export const SupportingActivitiesDrawer: React.FC<SupportingActivitiesDrawerProps> = ({
  moduleNum,
  title,
  defaultOpen = false,
  children,
}) => {
  const [open, setOpen] = useState<boolean>(defaultOpen);
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const isAr = locale === 'ar';
  const breakdown = useMemo(() => computeModuleBreakdown(moduleNum), [moduleNum]);
  const m2Coursework = moduleNum === 2 ? getLedgerItem('m2-python-libs-coursework') : undefined;
  const m2Checkpoint = moduleNum === 2 ? getLedgerItem('m2-python-libs-recall') : undefined;

  return (
    <section
      className="rm-supporting-card"
      aria-label={translate(
        { id: 'roadmap.supporting.aria', message: 'Module {num} Supporting Activities' },
        { num: moduleNum },
      )}
    >
      <button
        type="button"
        className="rm-sec-toggle"
        aria-expanded={open}
        onClick={() => setOpen((prev) => !prev)}
      >
        <span className="rm-sec-chevron" aria-hidden="true">
          {open ? '▾' : isAr ? '◂' : '▸'}
        </span>
        <div className="rm-supporting-title-wrap">
          <span className="rm-supporting-tag">
            <Translate id="roadmap.supporting.tag">Track B · SRE Dev Extension</Translate>
          </span>
          <strong>{title}</strong>
          <span className="rm-supporting-checkpoint">
            <Translate
              id="roadmap.supporting.checkpoint"
              values={{
                extDone: breakdown.extensionSummary.completed,
                extTotal: breakdown.extensionSummary.total,
                labsDone: breakdown.extensionLabs.filter((l) => l.status === 'Completed').length,
                labsTotal: breakdown.extensionLabs.length,
              }}
            >
              {'Extension: {extDone}/{extTotal} Reviewed · Labs: {labsDone}/{labsTotal}'}
            </Translate>
            {m2Checkpoint
              ? ` · ${translate({ id: 'roadmap.supporting.pyLabPrefix', message: 'Python Libraries Lab:' })} ${getStatusLabel(m2Checkpoint.status, locale)}`
              : ''}
          </span>
        </div>
      </button>
      <div className={`rm-sec-body ${open ? '' : 'rm-sec-body--collapsed'}`}>
        <p className="rm-supporting-disclaimer">
          <Translate
            id="roadmap.supporting.disclaimer"
            values={{
              cycle: (
                <strong>
                  <Translate id="roadmap.supporting.cycle">
                    Study → Adaptive Section Assessment → Review
                  </Translate>
                </strong>
              ),
            }}
          >
            {
              'Each SRE Dev Extension section follows the same {cycle} cycle while keeping Track B percentages and requirements cleanly separated from the 51 official Sections.'
            }
          </Translate>{' '}
          <Link to="/sre-dev/next-actions">
            <Translate id="roadmap.supporting.viewQueueLink">View full study queue →</Translate>
          </Link>
        </p>

        {(breakdown.extensionSections.length > 0 || breakdown.extensionLabs.length > 0 || m2Coursework) && (
          <div className="rm-ext-tracker">
            {m2Coursework && (
              <div className="rm-ext-row rm-ext-row--lab">
                <div>
                  <span className="rm-lab-kicker">
                    <Translate id="roadmap.supporting.kickerCoursework">Theoretical Coursework</Translate>
                  </span>
                  <strong>{m2Coursework.title}</strong>
                </div>
                <StatusBadge status={m2Coursework.status} />
              </div>
            )}
            {breakdown.extensionSections.map((ext) => (
              <div key={ext.id} className="rm-ext-row">
                <div>
                  <strong>{ext.title}</strong>
                  <div className="rm-stage-pills">
                    <span className={`rm-stage-pill ${ext.study_stages?.studied ? 'rm-stage-pill--done' : ''}`}>
                      {ext.study_stages?.studied ? '✓' : '○'}{' '}
                      <Translate id="roadmap.supporting.pillStudied">Studied</Translate>
                    </span>
                    <span className={`rm-stage-pill ${ext.study_stages?.quiz_completed ? 'rm-stage-pill--done' : ''}`}>
                      {ext.study_stages?.quiz_completed ? '✓' : '○'}{' '}
                      <Translate id="roadmap.supporting.pillAssessment">Adaptive Assessment</Translate>
                    </span>
                    <span className={`rm-stage-pill ${ext.study_stages?.reviewed ? 'rm-stage-pill--done' : ''}`}>
                      {ext.study_stages?.reviewed ? '✓' : '○'}{' '}
                      <Translate id="roadmap.supporting.pillReviewed">Reviewed</Translate>
                    </span>
                  </div>
                </div>
                <StatusBadge status={ext.status} />
              </div>
            ))}
            {breakdown.extensionLabs.map((lab) => (
              <div key={lab.id} className="rm-ext-row rm-ext-row--lab">
                <div>
                  <span className="rm-lab-kicker">
                    <Translate id="roadmap.supporting.kickerLab">Track B Supporting Lab</Translate>
                  </span>
                  <strong>{lab.title}</strong>
                </div>
                <StatusBadge status={lab.status} />
              </div>
            ))}
          </div>
        )}
        {children}
      </div>
    </section>
  );
};
