import {
  PROGRESS_LEDGER,
  getLedgerItem,
  getModuleSections,
  type LedgerStatus,
  type ProgressLedgerItem,
} from './progressLedger';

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

export interface ModuleProgressBreakdown {
  moduleNum: number;
  moduleId: string;
  route: string;
  moduleItem: ProgressLedgerItem | undefined;
  status: LedgerStatus;
  sections: ProgressLedgerItem[];
  sectionSummary: CategoryProgressSummary;
  quizItem: ProgressLedgerItem | undefined;
  interviewItem: ProgressLedgerItem | undefined;
  hiveboxItem: ProgressLedgerItem | undefined;
  allGatesCompleted: boolean;
}

function summarizeGroup(items: ProgressLedgerItem[]): CategoryProgressSummary {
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

  // Strictly Completed / Total without fractional inflation.
  const pct = Math.round((completed / total) * 100);
  return {
    total,
    completed,
    inProgress,
    needsReview,
    blocked,
    notStarted,
    strictPct: pct,
    weightedPct: pct,
  };
}

export function computeModuleBreakdown(moduleNum: number): ModuleProgressBreakdown {
  const moduleId = `module-0${moduleNum}`;
  const moduleItem = getLedgerItem(moduleId);
  const sections = getModuleSections(moduleNum);
  const sectionSummary = summarizeGroup(sections);
  const quizItem = moduleNum <= 6 ? getLedgerItem(`quiz-m${moduleNum}`) : undefined;
  const interviewItem = getLedgerItem(`interview-m${moduleNum}`);
  const hiveboxItem = getLedgerItem(`hivebox-phase-${moduleNum}`);
  const capstoneItem = moduleNum === 7 ? getLedgerItem('capstone-module-7') : undefined;

  const allSectionsDone = sections.length > 0 && sections.every((s) => s.status === 'Completed');
  const quizDone = moduleNum > 6 || quizItem?.status === 'Completed';
  const interviewDone = interviewItem?.status === 'Completed';
  const hiveboxDone = hiveboxItem?.status === 'Completed';
  const capstoneDone = moduleNum !== 7 || !capstoneItem || capstoneItem.status === 'Completed';

  return {
    moduleNum,
    moduleId,
    route: `/foundations/${moduleId}`,
    moduleItem,
    status: moduleItem?.status ?? 'Not Started',
    sections,
    sectionSummary,
    quizItem,
    interviewItem,
    hiveboxItem,
    allGatesCompleted: allSectionsDone && quizDone && interviewDone && hiveboxDone && capstoneDone,
  };
}

export function computeDashboardMetrics() {
  const items = PROGRESS_LEDGER.items;
  const allOfficialSections = items.filter((i) => i.category === 'section');
  const overallRoadmapSummary = summarizeGroup(allOfficialSections);

  const moduleBreakdowns: ModuleProgressBreakdown[] = [1, 2, 3, 4, 5, 6, 7].map((num) =>
    computeModuleBreakdown(num),
  );
  const module2Breakdown = moduleBreakdowns[1];
  const module2Summary = module2Breakdown.sectionSummary;

  const coreModules = items.filter((i) => i.category === 'module');
  const coreSummary = overallRoadmapSummary;

  const hiveboxItems = items.filter((i) => i.category === 'hivebox');
  const hiveboxSummary = summarizeGroup(hiveboxItems);

  const gateItems = items.filter((i) => i.category === 'gate');
  const gateSummary = summarizeGroup(gateItems);

  const capstoneItems = items.filter((i) => i.category === 'capstone');
  const supportingItems = items.filter((i) => i.category === 'supporting');
  const supportingSummary = summarizeGroup(supportingItems);

  const overallSummary = summarizeGroup(allOfficialSections);

  const studyNowItems = items.filter(
    (i) =>
      (i.category === 'section' || i.category === 'interview' || i.category === 'quiz') &&
      (i.status === 'In Progress' || i.status === 'Needs Review'),
  );

  const practiceNowItems = items.filter(
    (i) =>
      (i.category === 'supporting' || i.category === 'hivebox') &&
      (i.status === 'In Progress' ||
        i.status === 'Needs Review' ||
        i.id === 'm2-bash-healthcheck-lab'),
  );

  const unblockedNextUp = items.filter(
    (i) =>
      i.status === 'Not Started' &&
      (i.id === 'quiz-m2' ||
        i.id === 'interview-m2' ||
        i.id === 'gate-r0' ||
        i.id === 'module-03' ||
        i.id === 'hivebox-phase-3'),
  );

  return {
    overallRoadmapSummary,
    overallSummary,
    coreSummary,
    module2Summary,
    module2Breakdown,
    moduleBreakdowns,
    hiveboxSummary,
    gateSummary,
    supportingSummary,
    module2SubItems: module2Breakdown.sections,
    coreModules,
    hiveboxItems,
    gateItems,
    capstoneItems,
    supportingItems,
    studyNowItems,
    practiceNowItems,
    unblockedNextUp,
    pctOfModule(moduleId: string): number {
      const m = moduleId.match(/^module-0?(\d+)$/);
      if (!m) return 0;
      const found = moduleBreakdowns.find((b) => b.moduleNum === Number(m[1]));
      return found ? found.sectionSummary.strictPct : 0;
    },
  };
}
