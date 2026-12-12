import React from 'react';
import Link from '@docusaurus/Link';

export type DashboardTabId =
  | 'overview'
  | 'learning'
  | 'hivebox'
  | 'career'
  | 'next-actions';

const TABS: Array<{ id: DashboardTabId; label: string; to: string }> = [
  { id: 'overview', label: 'Overview', to: '/sre-dev' },
  { id: 'learning', label: 'Learning Progress', to: '/sre-dev/learning-progress' },
  { id: 'hivebox', label: 'HiveBox', to: '/sre-dev/hivebox' },
  { id: 'career', label: 'Career Readiness', to: '/sre-dev/career-readiness' },
  { id: 'next-actions', label: 'Next Actions', to: '/sre-dev/next-actions' },
];

export const DashboardTabs: React.FC<{ active: DashboardTabId }> = ({ active }) => {
  return (
    <nav className="sre-tabs" aria-label="SRE Dev Dashboard Sections">
      {TABS.map((tab) => (
        <Link
          key={tab.id}
          to={tab.to}
          className={`sre-tab ${active === tab.id ? 'sre-tab--active' : ''}`}
          aria-current={active === tab.id ? 'page' : undefined}
        >
          {tab.label}
        </Link>
      ))}
    </nav>
  );
};

export interface ProgressBarProps {
  label: string;
  strictPct: number;
  weightedPct: number;
  detail: string;
}

export const ProgressBarCard: React.FC<ProgressBarProps> = ({
  label,
  strictPct,
  weightedPct,
  detail,
}) => {
  return (
    <div className="sre-progress-wrap">
      <div className="sre-progress-meta">
        <span><strong>{label}:</strong> Verified {strictPct}%</span>
        <span>Active Coverage: {weightedPct}%</span>
      </div>
      <div className="sre-progress-track" aria-label={`${label} progress`}>
        <div
          className={`sre-progress-fill ${strictPct > 0 ? '' : 'sre-progress-fill--active'}`}
          style={{ width: `${Math.max(strictPct > 0 ? strictPct : weightedPct, 3)}%` }}
        />
      </div>
      <div className="sre-mini-meta">{detail}</div>
    </div>
  );
};
