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
  const { sectionSummary, status, quizItem, interviewItem, hiveboxItem, allGatesCompleted } =
    breakdown;

  return (
    <section className="rm-mod-overview" aria-label={`Module ${moduleNum} Overview`}>
      <div className="rm-mod-overview__top">
        <div>
          <span className="rm-eyebrow">A. Module Overview &amp; Official Flow</span>
          <div className="rm-mod-overview__headline">
            <h3 className="rm-mod-overview__title">
              Module {moduleNum} Progress: {sectionSummary.strictPct}% ({sectionSummary.completed}/
              {sectionSummary.total} Official Sections)
            </h3>
            <StatusBadge status={status} />
          </div>
          <p className="rm-mod-overview__note">
            Section progress tracks only official Sections ({moduleNum}.1–{moduleNum}.
            {sectionSummary.total}). Module status becomes <strong>Completed</strong> only after all
            official Sections, Quiz, Interview Questions, and the corresponding HiveBox phase pass
            explicit confirmation.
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
          <h3>Module Completion Gates</h3>
          <ul className="rm-gates-list">
            <li>
              <span>1. Official Sections ({sectionSummary.completed}/{sectionSummary.total})</span>
              <StatusBadge
                status={
                  sectionSummary.completed === sectionSummary.total && sectionSummary.total > 0
                    ? 'Completed'
                    : sectionSummary.completed > 0 || sectionSummary.inProgress > 0
                      ? 'In Progress'
                      : 'Not Started'
                }
              />
            </li>
            {quizItem && (
              <li>
                <span>2. Module {moduleNum} Quiz</span>
                <StatusBadge status={quizItem.status} />
              </li>
            )}
            {interviewItem && (
              <li>
                <span>{quizItem ? '3.' : '2.'} Interview Questions</span>
                <StatusBadge status={interviewItem.status} />
              </li>
            )}
            {hiveboxItem && (
              <li>
                <span>{quizItem ? '4.' : '3.'} HiveBox Phase {moduleNum}</span>
                <StatusBadge status={hiveboxItem.status} />
              </li>
            )}
          </ul>
          {!allGatesCompleted && (
            <div className="rm-gate-warning">
              Module remains <strong>{status}</strong> until all required gates above are
              Completed.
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
          <span>
            <strong>Rule:</strong> Mark <code>{sectionId}</code> Completed only after studying the
            material and finishing its checkpoint questions.
          </span>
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
          <span className="rm-supporting-tag">Supporting / Non-Official</span>
          <strong>{title}</strong>
          {m2Checkpoint && (
            <span className="rm-supporting-checkpoint">
              Active Checkpoint: Python DevOps Libraries → Practical Recall Lab ({m2Checkpoint.status})
            </span>
          )}
        </div>
      </button>
      <div className={`rm-sec-body ${open ? '' : 'rm-sec-body--collapsed'}`}>
        <p className="rm-supporting-disclaimer">
          Supporting SRE Dev engineering exercises strengthen operational depth, but are{' '}
          <strong>kept separate from official numbered Sections</strong> and never inflate official
          Roadmap percentages.{' '}
          <Link to="/sre-dev/next-actions">View full practice queue →</Link>
        </p>
        {children}
      </div>
    </section>
  );
};
