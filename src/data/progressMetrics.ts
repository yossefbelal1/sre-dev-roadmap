import {
  PROGRESS_LEDGER,
  type LedgerStatus,
  type ProgressLedgerItem,
} from './progressLedger';

const STATUS_WEIGHT: Record<LedgerStatus, number> = {
  Completed: 1,
  'Needs Review': 0.5,
  'In Progress': 0.25,
  Blocked: 0.15,
  'Not Started': 0,
};

export interface CategoryProgressSummary {
  total: number;
  completed: number;
  inProgress: number;
  needsReview: number;
  blocked: number;
  notStarted: number;
  strictPct: number;
  weightedPct: number;
}

function summarizeGroup(
  items: ProgressLedgerItem[],
  customWeights?: Record<string, number>,
): CategoryProgressSummary {
  const total = items.length;
  if (total === 0) {
    return {
      total: 0,
      completed: 0,
      inProgress: 0,
      needsReview: 0,
      blocked: 0,
      notStarted: 0,
      strictPct: 0,
      weightedPct: 0,
    };
  }
  const completed = items.filter((i) => i.status === 'Completed').length;
  const inProgress = items.filter((i) => i.status === 'In Progress').length;
  const needsReview = items.filter((i) => i.status === 'Needs Review').length;
  const blocked = items.filter((i) => i.status === 'Blocked').length;
  const notStarted = items.filter((i) => i.status === 'Not Started').length;

  const weightSum = items.reduce((acc, item) => {
    if (customWeights && typeof customWeights[item.id] === 'number') {
      return acc + customWeights[item.id];
    }
    return acc + (STATUS_WEIGHT[item.status] ?? 0);
  }, 0);

  return {
    total,
    completed,
    inProgress,
    needsReview,
    blocked,
    notStarted,
    strictPct: Math.round((completed / total) * 100),
    weightedPct: Math.round((weightSum / total) * 100),
  };
}

export function computeDashboardMetrics() {
  const items = PROGRESS_LEDGER.items;
  const module2SubItems = items.filter(
    (i) => (i.category === 'topic' || i.category === 'lab') && i.id.startsWith('m2-'),
  );
  const module2Summary = summarizeGroup(module2SubItems);

  const coreModules = items.filter((i) => i.category === 'module');
  const coreSummary = summarizeGroup(coreModules, {
    'module-02': module2Summary.weightedPct / 100,
  });

  const hiveboxItems = items.filter((i) => i.category === 'hivebox');
  const hiveboxSummary = summarizeGroup(hiveboxItems);

  const gateItems = items.filter((i) => i.category === 'gate');
  const gateSummary = summarizeGroup(gateItems);

  const capstoneItems = items.filter((i) => i.category === 'capstone');
  const overallSummary = summarizeGroup(items);

  const studyNowItems = items.filter(
    (i) =>
      i.experience_scope === 'learning' &&
      (i.status === 'In Progress' || i.status === 'Needs Review'),
  );

  const practiceNowItems = items.filter(
    (i) =>
      i.experience_scope === 'practical_implementation' &&
      (i.category === 'topic' || i.category === 'lab' || i.category === 'hivebox') &&
      (i.status === 'In Progress' || i.status === 'Needs Review' || i.id === 'm2-bash-healthcheck-lab'),
  );

  const unblockedNextUp = items.filter(
    (i) => i.status === 'Not Started' && (i.id === 'm2-quiz-interview' || i.id === 'gate-r0' || i.id === 'module-03' || i.id === 'hivebox-phase-3'),
  );

  return {
    overallSummary,
    coreSummary,
    module2Summary,
    hiveboxSummary,
    gateSummary,
    module2SubItems,
    coreModules,
    hiveboxItems,
    gateItems,
    capstoneItems,
    studyNowItems,
    practiceNowItems,
    unblockedNextUp,
    weightOf(item: ProgressLedgerItem): number {
      if (item.id === 'module-02') {
        return module2Summary.weightedPct;
      }
      return Math.round((STATUS_WEIGHT[item.status] ?? 0) * 100);
    },
  };
}
