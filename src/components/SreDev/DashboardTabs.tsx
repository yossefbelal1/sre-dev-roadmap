import React from 'react';
import Link from '@docusaurus/Link';
import Translate, { translate } from '@docusaurus/Translate';

export type DashboardTabId =
  | 'overview'
  | 'learning'
  | 'hivebox'
  | 'career'
  | 'next-actions';

export const DashboardTabs: React.FC<{ active: DashboardTabId }> = ({ active }) => {
  const tabs: Array<{ id: DashboardTabId; label: string; to: string }> = [
    { id: 'overview', label: translate({ id: 'sreDev.tabs.overview', message: 'Overview' }), to: '/sre-dev' },
    {
      id: 'learning',
      label: translate({ id: 'sreDev.tabs.learning', message: 'Learning Progress' }),
      to: '/sre-dev/learning-progress',
    },
    { id: 'hivebox', label: translate({ id: 'sreDev.tabs.hivebox', message: 'HiveBox' }), to: '/sre-dev/hivebox' },
    {
      id: 'career',
      label: translate({ id: 'sreDev.tabs.career', message: 'Career Readiness' }),
      to: '/sre-dev/career-readiness',
    },
    {
      id: 'next-actions',
      label: translate({ id: 'sreDev.tabs.nextActions', message: 'Next Actions' }),
      to: '/sre-dev/next-actions',
    },
  ];

  return (
    <nav
      className="sre-tabs"
      aria-label={translate({ id: 'sreDev.tabs.aria', message: 'SRE Dev Dashboard Sections' })}
    >
      {tabs.map((tab) => (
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
  detail,
}) => {
  return (
    <div className="sre-progress-wrap">
      <div className="sre-progress-meta">
        <span><strong>{label}:</strong> {strictPct}%</span>
        <span><Translate id="sreDev.progressBar.verifiedUnit">Verified Sections / Items</Translate></span>
      </div>
      <div
        className="sre-progress-track"
        aria-label={translate({ id: 'sreDev.progressBar.aria', message: '{label} progress' }, { label })}
      >
        <div
          className={`sre-progress-fill ${strictPct > 0 ? '' : 'sre-progress-fill--active'}`}
          style={{ width: `${Math.max(strictPct, strictPct > 0 ? 4 : 0)}%` }}
        />
      </div>
      <div className="sre-mini-meta">{detail}</div>
    </div>
  );
};
