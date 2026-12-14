import rawProgressJson from '@site/static/data/progress.json';

export type LedgerStatus =
  | 'Not Started'
  | 'In Progress'
  | 'Studied'
  | 'Quiz Completed'
  | 'Reviewed'
  | 'Completed'
  | 'Needs Review'
  | 'Blocked';

export type LedgerCategory =
  | 'module'
  | 'section'
  | 'extension_section'
  | 'quiz'
  | 'interview'
  | 'hivebox'
  | 'supporting'
  | 'capstone'
  | 'gate'
  | 'topic'
  | 'lab';

export type ExperienceScope = 'learning' | 'practical_implementation' | 'operational_experience';

export interface StudyStages {
  studied: boolean;
  quiz_completed: boolean;
  reviewed: boolean;
}

export interface GovernanceNote {
  status: LedgerStatus;
  note: string;
}

export interface SubtopicCoverage {
  checked: number;
  total: number;
}

export interface AssessmentMetadata {
  section_id: string;
  question_count: number;
  topic_coverage: { covered: number; total: number } | number;
  score: number;
  critical_gaps: string[];
  remediation_status: string;
  assessment_date: string;
}

export interface ProgressLedgerItem {
  id: string;
  category: LedgerCategory;
  title: string;
  track: string;
  experience_scope: ExperienceScope;
  applicable: boolean;
  status: LedgerStatus;
  study_stages: StudyStages | null;
  subtopic_coverage?: SubtopicCoverage | null;
  assessment_metadata?: AssessmentMetadata | null;
  evidence_urls: string[];
  governance_note: GovernanceNote | null;
  completion_date: string | null;
  notes: string;
  last_updated: string;
}

export interface ModuleManifestSpec {
  official_sections: string[];
  extension_sections: string[];
  module_quiz: string | null;
  module_interview: string | null;
  official_practical_labs: string[];
  extension_labs: string[];
  hivebox_phase: string | null;
}

export interface ProgressHistoryEntry {
  entry_id: string;
  timestamp: string;
  item_id: string;
  previous_status: LedgerStatus | null;
  new_status: LedgerStatus;
  evidence_url: string | null;
  notes: string;
  source: string;
  actor: string;
  workflow_run_id: string | null;
}

export interface ProgressLedgerDocument {
  schema_version: string;
  project: string;
  last_updated: string;
  privacy_policy: {
    sanitized_public_only: boolean;
    authoritative_private_source: string;
  };
  experience_summary: {
    learning_stage: string;
    practical_implementation: string;
    operational_experience_years: number;
    separation_note: string;
  };
  completion_manifest: {
    modules: Record<string, ModuleManifestSpec>;
  };
  items: ProgressLedgerItem[];
  history: ProgressHistoryEntry[];
}

export const PROGRESS_LEDGER: ProgressLedgerDocument = rawProgressJson as ProgressLedgerDocument;

const ITEM_MAP = new Map<string, ProgressLedgerItem>(
  PROGRESS_LEDGER.items.map((item) => [item.id, item]),
);

export function getLedgerItem(id: string): ProgressLedgerItem | undefined {
  return ITEM_MAP.get(id);
}

export function getModuleSections(moduleNum: number): ProgressLedgerItem[] {
  const prefix = `sec-${moduleNum}-`;
  return PROGRESS_LEDGER.items.filter(
    (item) => item.category === 'section' && item.id.startsWith(prefix),
  );
}

export function syncLedgerStatus<T extends LedgerStatus | 'Planned'>(id: string, fallback: T): T {
  const found = ITEM_MAP.get(id);
  return found ? (found.status as T) : fallback;
}

export function syncLedgerUpdated(id: string, fallback: string): string {
  return ITEM_MAP.get(id)?.last_updated ?? fallback;
}
