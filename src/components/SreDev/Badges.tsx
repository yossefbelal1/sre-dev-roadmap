import React from 'react';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {
  getDepthLabel,
  getSourceLabel,
  getStatusLabel,
  getTrackLabel,
  LearningDepth,
  ProgressStatus,
  RoadmapTrack,
  SourceType,
} from '../../data/sreDevData';

export const SourceBadge: React.FC<{ type: SourceType }> = ({ type }) => {
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const label = getSourceLabel(type, locale);
  const map: Record<SourceType, { icon: string; cls: string }> = {
    original: { icon: '📘', cls: 'sre-badge--original' },
    extension: { icon: '🧭', cls: 'sre-badge--extension' },
    future: { icon: '🚀', cls: 'sre-badge--future' },
  };
  const item = map[type];
  return (
    <span className={`sre-badge ${item.cls}`} title={label}>
      <span aria-hidden="true">{item.icon}</span> {label}
    </span>
  );
};

export const DepthBadge: React.FC<{ depth: LearningDepth }> = ({ depth }) => {
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const labels = getDepthLabel(depth, locale);
  const map: Record<LearningDepth, { icon: string; cls: string }> = {
    'Hands-on': { icon: '🛠', cls: 'sre-depth--handson' },
    Understand: { icon: '🧠', cls: 'sre-depth--understand' },
    Awareness: { icon: '👁', cls: 'sre-depth--awareness' },
    Deferred: { icon: '⏳', cls: 'sre-depth--deferred' },
  };
  const cfg = map[depth];
  return (
    <span className={`sre-badge ${cfg.cls}`} title={labels.full}>
      <span aria-hidden="true">{cfg.icon}</span> {labels.short}
    </span>
  );
};

export const TrackBadge: React.FC<{ track: RoadmapTrack }> = ({ track }) => {
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const label = getTrackLabel(track, locale);
  const isOrig = track === 'Track A: Original Roadmap';
  return (
    <span className={`sre-badge ${isOrig ? 'sre-badge--original' : 'sre-badge--extension'}`} title={label}>
      <span aria-hidden="true">{isOrig ? '📘' : '🧭'}</span> {label}
    </span>
  );
};

export const StatusBadge: React.FC<{ status: ProgressStatus }> = ({ status }) => {
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const label = getStatusLabel(status, locale);
  const map: Record<ProgressStatus, { icon: string; cls: string }> = {
    Completed: { icon: '✓', cls: 'sre-status--completed' },
    Reviewed: { icon: '✔', cls: 'sre-status--reviewed' },
    'Quiz Completed': { icon: '📝', cls: 'sre-status--quiz' },
    Studied: { icon: '📖', cls: 'sre-status--studied' },
    'In Progress': { icon: '◐', cls: 'sre-status--progress' },
    'Needs Review': { icon: '⚑', cls: 'sre-status--review' },
    'Not Started': { icon: '○', cls: 'sre-status--notstarted' },
    Blocked: { icon: '⛔', cls: 'sre-status--blocked' },
    Planned: { icon: '🗓', cls: 'sre-status--planned' },
    'Not Applicable': { icon: '—', cls: 'sre-status--na' },
  };
  const cfg = map[status];
  return (
    <span className={`sre-status ${cfg.cls}`}>
      <span aria-hidden="true">{cfg.icon}</span> {label}
    </span>
  );
};
