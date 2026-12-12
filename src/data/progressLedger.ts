import rawProgressJson from '@site/static/data/progress.json';

export type LedgerStatus =
  | 'Completed'
  | 'In Progress'
  | 'Not Started'
  | 'Needs Review'
  | 'Blocked';

export type LedgerCategory =
  | 'module'
  | 'section'
  | 'quiz'
  | 'interview'
  | 'hivebox'
  | 'supporting'
  | 'capstone'
  | 'gate'
  | 'topic'
  | 'lab';

export type ExperienceScope = 'learning' | 'practical_implementation' | 'operational_experience';

export interface ProgressLedgerItem {
  id: string;
  category: LedgerCategory;
  title: string;
  track: string;
  experience_scope: ExperienceScope;
  status: LedgerStatus;
  evidence_urls: string[];
  completion_date: string | null;
  notes: string;
  last_updated: string;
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
