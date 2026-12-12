import React from 'react';
import { LearningDepth, ProgressStatus, RoadmapTrack, SourceType } from '../../data/sreDevData';

export const SourceBadge: React.FC<{ type: SourceType }> = ({ type }) => {
  const map: Record<SourceType, { label: string; icon: string; cls: string }> = {
    original: { label: 'Original Roadmap', icon: '📘', cls: 'sre-badge--original' },
    extension: { label: 'SRE Dev Extension', icon: '🧭', cls: 'sre-badge--extension' },
    future: { label: 'Future Specialization', icon: '🚀', cls: 'sre-badge--future' },
  };
  const item = map[type];
  return (
    <span className={`sre-badge ${item.cls}`} title={item.label}>
      <span aria-hidden="true">{item.icon}</span> {item.label}
    </span>
  );
};

export const DepthBadge: React.FC<{ depth: LearningDepth }> = ({ depth }) => {
  const map: Record<LearningDepth, { label: string; icon: string; cls: string }> = {
    'Hands-on': { label: 'Hands-on (Required Proof)', icon: '🛠', cls: 'sre-depth--handson' },
    Understand: { label: 'Understand (Concept)', icon: '🧠', cls: 'sre-depth--understand' },
    Awareness: { label: 'Awareness Only', icon: '👁', cls: 'sre-depth--awareness' },
    Deferred: { label: 'Deferred (Post-Core)', icon: '⏳', cls: 'sre-depth--deferred' },
  };
  const cfg = map[depth];
  return (
    <span className={`sre-badge ${cfg.cls}`} title={cfg.label}>
      <span aria-hidden="true">{cfg.icon}</span> {depth}
    </span>
  );
};

export const TrackBadge: React.FC<{ track: RoadmapTrack }> = ({ track }) => {
  const isOrig = track === 'Track A: Original Roadmap';
  return (
    <span className={`sre-badge ${isOrig ? 'sre-badge--original' : 'sre-badge--extension'}`} title={track}>
      <span aria-hidden="true">{isOrig ? '📘' : '🧭'}</span> {track}
    </span>
  );
};

export const StatusBadge: React.FC<{ status: ProgressStatus }> = ({ status }) => {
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
      <span aria-hidden="true">{cfg.icon}</span> {status}
    </span>
  );
};
