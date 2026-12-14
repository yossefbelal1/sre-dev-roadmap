import React, { useEffect, useMemo, useState } from 'react';
import Link from '@docusaurus/Link';
import { getLedgerItem } from '../../data/progressLedger';
import { computeModuleBreakdown } from '../../data/progressMetrics';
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
    <section className="rm-mod-overview" aria-label={`Module ${moduleNum} Overview`}>
      <div className="rm-mod-overview__top">
        <div>
          <span className="rm-eyebrow">A. Module Overview &amp; Learning Workflow</span>
          <div className="rm-mod-overview__headline">
            <h3 className="rm-mod-overview__title">
              Module {moduleNum} Official Progress: {sectionSummary.strictPct}% ({sectionSummary.completed}/
              {sectionSummary.total} Reviewed · {sectionSummary.studied}/{sectionSummary.total} Studied)
            </h3>
            <StatusBadge status={status} />
          </div>
          <p className="rm-mod-overview__note">
            Workflow: <strong>Study → Adaptive Section Assessment → Review → Interview → Practical Lab → HiveBox</strong>.
            Official percentage counts reviewed/completed official Sections ({moduleNum}.1–{moduleNum}.
            {sectionSummary.total}) separately from SRE Dev Extension ({extensionSummary.completed}/
            {extensionSummary.total}).
            {subtopicCoverage.total > 0 && (
              <>
                {' '}Subtopic Coverage (<strong>{subtopicCoverage.checked}/{subtopicCoverage.total}</strong> checked) reflects studied tracker checkboxes only — not independent review or mastery.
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
          <h3>Learning Objectives</h3>
          <ul>
            {objectives.map((obj) => (
              <li key={obj}>{obj}</li>
            ))}
          </ul>
          <div className="rm-focus-pill">
            <strong>Official Focus Areas:</strong> {focusAreasText}
          </div>
        </div>

        <div className="rm-subbox">
          <h3>Module Learning Workflow &amp; Gates</h3>
          <ul className="rm-gates-list">
            {subtopicCoverage.total > 0 && (
              <li>
                <span>0. Subtopic Tracker Coverage ({subtopicCoverage.checked}/{subtopicCoverage.total})</span>
                <StatusBadge status="Studied" />
              </li>
            )}
            <li>
              <span>1. Official Sections Reviewed ({sectionSummary.completed}/{sectionSummary.total} Reviewed · {sectionSummary.studied}/{sectionSummary.total} Studied)</span>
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
              <span>2. SRE Dev Extension Track B — Independent ({extensionSummary.completed}/{extensionSummary.total})</span>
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
              <span>3. Module {moduleNum} Quiz</span>
              <StatusBadge status={quizItem ? quizItem.status : 'Not Applicable'} />
            </li>
            {interviewItem && (
              <li>
                <span>4. Interview Questions</span>
                <StatusBadge status={interviewItem.status} />
              </li>
            )}
            <li>
              <span>5. Official Practical Labs ({officialPracticalLabs.filter((l) => l.status === 'Completed').length}/{officialPracticalLabs.length})</span>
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
                <span>6. HiveBox Phase {moduleNum}</span>
                <StatusBadge status={hiveboxItem.status} />
              </li>
            )}
          </ul>
          {governanceNote && (
            <div className="rm-gov-note">
              <strong>Separate Repo Governance Note ({governanceNote.status}):</strong>{' '}
              {governanceNote.note}
            </div>
          )}
          {!allGatesCompleted && (
            <div className="rm-gate-warning">
              Original Module stays <strong>{status}</strong> until Official Sections, Quiz, Interview, Official Practical Labs, and HiveBox gates are closed. Track B extension sections and labs remain tracked independently.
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
          aria-label={`Toggle ${title || anchorId}`}
          onClick={(e) => {
            e.stopPropagation();
            setOpen((prev) => !prev);
          }}
        >
          <span className="rm-sec-chevron" aria-hidden="true">
            {open ? '▾' : '▸'}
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
          <div className="rm-stage-pills" aria-label="Section 3-step learning stages">
            <span className={`rm-stage-pill ${item?.study_stages?.studied ? 'rm-stage-pill--done' : ''}`}>
              {item?.study_stages?.studied ? '✓' : '○'} 1. Studied
            </span>
            <span className={`rm-stage-pill ${item?.study_stages?.quiz_completed ? 'rm-stage-pill--done' : ''}`}>
              {item?.study_stages?.quiz_completed ? '✓' : '○'} 2. Adaptive Assessment
            </span>
            <span className={`rm-stage-pill ${item?.study_stages?.reviewed ? 'rm-stage-pill--done' : ''}`}>
              {item?.study_stages?.reviewed ? '✓' : '○'} 3. Reviewed
            </span>
            {item?.subtopic_coverage && (
              <span className="rm-stage-pill rm-stage-pill--done">
                ✓ Subtopics: {item.subtopic_coverage.checked}/{item.subtopic_coverage.total}
              </span>
            )}
            {item?.assessment_metadata && (
              <span className="rm-stage-pill rm-stage-pill--done">
                Score: {item.assessment_metadata.score}% ({item.assessment_metadata.question_count}Q)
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
          <span className="rm-gate-kicker">{kind.toUpperCase()} GATE</span>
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
          <strong>Recorded Gate Note:</strong> {item.notes}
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
  const breakdown = useMemo(() => computeModuleBreakdown(moduleNum), [moduleNum]);
  const m2Coursework = moduleNum === 2 ? getLedgerItem('m2-python-libs-coursework') : undefined;
  const m2Checkpoint = moduleNum === 2 ? getLedgerItem('m2-python-libs-recall') : undefined;

  return (
    <section className="rm-supporting-card" aria-label={`Module ${moduleNum} Supporting Activities`}>
      <button
        type="button"
        className="rm-sec-toggle"
        aria-expanded={open}
        onClick={() => setOpen((prev) => !prev)}
      >
        <span className="rm-sec-chevron" aria-hidden="true">
          {open ? '▾' : '▸'}
        </span>
        <div className="rm-supporting-title-wrap">
          <span className="rm-supporting-tag">Track B · SRE Dev Extension</span>
          <strong>{title}</strong>
          <span className="rm-supporting-checkpoint">
            Extension: {breakdown.extensionSummary.completed}/{breakdown.extensionSummary.total} Reviewed ·{' '}
            Labs: {breakdown.extensionLabs.filter((l) => l.status === 'Completed').length}/{breakdown.extensionLabs.length}
            {m2Checkpoint ? ` · Python Libraries Lab: ${m2Checkpoint.status}` : ''}
          </span>
        </div>
      </button>
      <div className={`rm-sec-body ${open ? '' : 'rm-sec-body--collapsed'}`}>
        <p className="rm-supporting-disclaimer">
          Each SRE Dev Extension section follows the same{' '}
          <strong>Study → Adaptive Section Assessment → Review</strong> cycle while keeping Track B percentages and
          requirements cleanly separated from the 51 official Sections.{' '}
          <Link to="/sre-dev/next-actions">View full study queue →</Link>
        </p>

        {(breakdown.extensionSections.length > 0 || breakdown.extensionLabs.length > 0 || m2Coursework) && (
          <div className="rm-ext-tracker">
            {m2Coursework && (
              <div className="rm-ext-row rm-ext-row--lab">
                <div>
                  <span className="rm-lab-kicker">Theoretical Coursework</span>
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
                      {ext.study_stages?.studied ? '✓' : '○'} Studied
                    </span>
                    <span className={`rm-stage-pill ${ext.study_stages?.quiz_completed ? 'rm-stage-pill--done' : ''}`}>
                      {ext.study_stages?.quiz_completed ? '✓' : '○'} Adaptive Assessment
                    </span>
                    <span className={`rm-stage-pill ${ext.study_stages?.reviewed ? 'rm-stage-pill--done' : ''}`}>
                      {ext.study_stages?.reviewed ? '✓' : '○'} Reviewed
                    </span>
                  </div>
                </div>
                <StatusBadge status={ext.status} />
              </div>
            ))}
            {breakdown.extensionLabs.map((lab) => (
              <div key={lab.id} className="rm-ext-row rm-ext-row--lab">
                <div>
                  <span className="rm-lab-kicker">Track B Supporting Lab</span>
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
