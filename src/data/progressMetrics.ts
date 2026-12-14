import {
  PROGRESS_LEDGER,
  getLedgerItem,
  getModuleSections,
  type GovernanceNote,
  type LedgerStatus,
  type ProgressLedgerItem,
} from './progressLedger';

export interface CategoryProgressSummary {
  total: number;
  completed: number;
  studied: number;
  quizCompleted: number;
  reviewed: number;
  inProgress: number;
  needsReview: number;
  blocked: number;
  notStarted: number;
  strictPct: number;
  studiedPct: number;
  weightedPct: number;
}

export interface SubtopicCoverageSummary {
  checked: number;
  total: number;
  pct: number;
}

export interface ModuleProgressBreakdown {
  moduleNum: number;
  moduleId: string;
  route: string;
  moduleItem: ProgressLedgerItem | undefined;
  status: LedgerStatus;
  sections: ProgressLedgerItem[];
  sectionSummary: CategoryProgressSummary;
  subtopicCoverage: SubtopicCoverageSummary;
  extensionSections: ProgressLedgerItem[];
  extensionSummary: CategoryProgressSummary;
  quizItem: ProgressLedgerItem | undefined;
  interviewItem: ProgressLedgerItem | undefined;
  officialPracticalLabs: ProgressLedgerItem[];
  extensionLabs: ProgressLedgerItem[];
  hiveboxItem: ProgressLedgerItem | undefined;
  governanceNote: GovernanceNote | null;
  allGatesCompleted: boolean;
}

export function isSectionMastered(item: ProgressLedgerItem): boolean {
  return item.status === 'Reviewed' || item.status === 'Completed';
}

export function isItemStudied(item: ProgressLedgerItem): boolean {
  if (item.study_stages) {
    return item.study_stages.studied;
  }
  return (
    item.status === 'Studied' ||
    item.status === 'Quiz Completed' ||
    item.status === 'Reviewed' ||
    item.status === 'Completed'
  );
}

function summarizeGroup(items: ProgressLedgerItem[]): CategoryProgressSummary {
  const applicable = items.filter((i) => i.applicable !== false);
  const total = applicable.length;
  if (total === 0) {
    return {
      total: 0,
      completed: 0,
      studied: 0,
      quizCompleted: 0,
      reviewed: 0,
      inProgress: 0,
      needsReview: 0,
      blocked: 0,
      notStarted: 0,
      strictPct: 0,
      studiedPct: 0,
      weightedPct: 0,
    };
  }
  const completed = applicable.filter((i) =>
    i.category === 'section' || i.category === 'extension_section'
      ? isSectionMastered(i)
      : i.status === 'Completed',
  ).length;
  const studied = applicable.filter((i) => isItemStudied(i)).length;
  const quizCompleted = applicable.filter(
    (i) => i.study_stages?.quiz_completed || i.status === 'Quiz Completed' || isSectionMastered(i),
  ).length;
  const reviewed = applicable.filter(
    (i) => i.study_stages?.reviewed || isSectionMastered(i),
  ).length;
  const inProgress = applicable.filter((i) => i.status === 'In Progress').length;
  const needsReview = applicable.filter((i) => i.status === 'Needs Review').length;
  const blocked = applicable.filter((i) => i.status === 'Blocked').length;
  const notStarted = applicable.filter((i) => i.status === 'Not Started').length;

  const pct = Math.round((completed / total) * 100);
  const studiedPct = Math.round((studied / total) * 100);
  return {
    total,
    completed,
    studied,
    quizCompleted,
    reviewed,
    inProgress,
    needsReview,
    blocked,
    notStarted,
    strictPct: pct,
    studiedPct,
    weightedPct: pct,
  };
}

export function computeModuleBreakdown(moduleNum: number): ModuleProgressBreakdown {
  const moduleId = `module-0${moduleNum}`;
  const moduleItem = getLedgerItem(moduleId);
  const manifestSpec = PROGRESS_LEDGER.completion_manifest?.modules?.[moduleId];

  const sections = manifestSpec
    ? manifestSpec.official_sections
        .map((id) => getLedgerItem(id))
        .filter((it): it is ProgressLedgerItem => Boolean(it))
    : getModuleSections(moduleNum);
  const sectionSummary = summarizeGroup(sections);

  const extensionSections = manifestSpec
    ? manifestSpec.extension_sections
        .map((id) => getLedgerItem(id))
        .filter((it): it is ProgressLedgerItem => Boolean(it))
    : [];
  const extensionSummary = summarizeGroup(extensionSections);

  const quizItem = manifestSpec
    ? manifestSpec.module_quiz
      ? getLedgerItem(manifestSpec.module_quiz)
      : undefined
    : moduleNum <= 6
      ? getLedgerItem(`quiz-m${moduleNum}`)
      : undefined;

  const interviewItem = manifestSpec
    ? manifestSpec.module_interview
      ? getLedgerItem(manifestSpec.module_interview)
      : undefined
    : getLedgerItem(`interview-m${moduleNum}`);

  const officialPracticalLabs = manifestSpec
    ? manifestSpec.official_practical_labs
        .map((id) => getLedgerItem(id))
        .filter((it): it is ProgressLedgerItem => Boolean(it))
    : [];

  const extensionLabs = manifestSpec
    ? manifestSpec.extension_labs
        .map((id) => getLedgerItem(id))
        .filter((it): it is ProgressLedgerItem => Boolean(it))
    : [];

  const hiveboxItem = manifestSpec
    ? manifestSpec.hivebox_phase
      ? getLedgerItem(manifestSpec.hivebox_phase)
      : undefined
    : getLedgerItem(`hivebox-phase-${moduleNum}`);

  const sectionsDone = sections.every((s) => !s.applicable || isSectionMastered(s));
  const quizDone = !quizItem || !quizItem.applicable || quizItem.status === 'Completed';
  const interviewDone = !interviewItem || !interviewItem.applicable || interviewItem.status === 'Completed';
  const labsDone = officialPracticalLabs.every((l) => !l.applicable || l.status === 'Completed');
  const hiveboxDone = !hiveboxItem || !hiveboxItem.applicable || hiveboxItem.status === 'Completed';

  const subtopicTotals = sections.reduce(
    (acc, sec) => {
      if (sec.subtopic_coverage) {
        acc.checked += sec.subtopic_coverage.checked;
        acc.total += sec.subtopic_coverage.total;
      }
      return acc;
    },
    { checked: 0, total: 0 },
  );
  const subtopicCoverage: SubtopicCoverageSummary = {
    checked: subtopicTotals.checked,
    total: subtopicTotals.total,
    pct: subtopicTotals.total > 0 ? Math.round((subtopicTotals.checked / subtopicTotals.total) * 100) : 0,
  };

  return {
    moduleNum,
    moduleId,
    route: `/foundations/${moduleId}`,
    moduleItem,
    status: moduleItem?.status ?? 'Not Started',
    sections,
    sectionSummary,
    subtopicCoverage,
    extensionSections,
    extensionSummary,
    quizItem,
    interviewItem,
    officialPracticalLabs,
    extensionLabs,
    hiveboxItem,
    governanceNote: hiveboxItem?.governance_note ?? null,
    // Track B extension sections stay strictly independent of Original Roadmap module closure gates.
    allGatesCompleted:
      sections.length > 0 &&
      sectionsDone &&
      quizDone &&
      interviewDone &&
      labsDone &&
      hiveboxDone,
  };
}

export function computeDashboardMetrics() {
  const items = PROGRESS_LEDGER.items;
  const allOfficialSections = items.filter((i) => i.category === 'section');
  const overallRoadmapSummary = summarizeGroup(allOfficialSections);

  const extensionSections = items.filter((i) => i.category === 'extension_section');
  const extensionSummary = summarizeGroup(extensionSections);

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
  const supportingItems = items.filter(
    (i) => i.category === 'supporting' || i.category === 'lab',
  );
  const supportingSummary = summarizeGroup(supportingItems);

  const overallSummary = summarizeGroup(allOfficialSections);

  const studyNowItems = items.filter(
    (i) =>
      (i.category === 'section' ||
        i.category === 'extension_section' ||
        i.category === 'interview' ||
        i.category === 'quiz') &&
      (i.status === 'In Progress' ||
        i.status === 'Studied' ||
        i.status === 'Quiz Completed' ||
        i.status === 'Needs Review'),
  );

  const practiceNowItems = items.filter(
    (i) =>
      (i.category === 'supporting' || i.category === 'lab' || i.category === 'hivebox') &&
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
    extensionSections,
    extensionSummary,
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
