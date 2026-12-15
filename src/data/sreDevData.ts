import {
  PROGRESS_LEDGER,
  getLedgerItem,
  syncLedgerStatus,
  syncLedgerUpdated,
} from './progressLedger';
import {
  AI_INFRA_SPECIALIZATION_STAGES_AR,
  CAPABILITY_LABELS_AR,
  CAREER_DIFFERENTIATION_MATRIX_AR,
  CAREER_SEQUENCE_DIRECTIVE_AR,
  CLASSIFICATION_LABELS_AR,
  CLOUD_SECURITY_FINOPS_MATRIX_AR,
  COMPETENCY_TIER_LABELS_AR,
  CORE_MODULE_OVERRIDES_AR,
  DEPTH_LABELS_AR,
  DOMAIN_LABELS_AR,
  EFFORT_HOURS_BREAKDOWN_AR,
  ENGINEERING_DEPTH_SCALE_AR,
  EVIDENCE_GATES_CAREER_AR,
  EXPERIENCE_SCOPE_LABELS_AR,
  FIVE_DIMENSION_PROGRESS_MODEL_AR,
  FOUNDATIONAL_GAPS_MATRIX_AR,
  GOVERNING_STANDARD_AR,
  HIVEBOX_PHASES_OVERRIDES_AR,
  HIVEBOX_SPECS_OVERRIDES_AR,
  MODULE_2_CLOSURE_SEQUENCE_AR,
  MODULE_2_TOPIC_OVERRIDES_AR,
  OUT_OF_SCOPE_FOR_FOUNDATION_AR,
  PLACEMENT_TAG_LABELS_AR,
  PREREQUISITE_SEQUENCE_RULES_AR,
  ROADMAP_2027_GAP_MATRIX_AR,
  SKILL_DISTRIBUTION_CATALOG_AR,
  SOURCE_LABELS_AR,
  SPRINT_CLOSURE_INVENTORY_AR,
  STATUS_LABELS_AR,
  THREE_MARKET_MOBILITY_MATRIX_AR,
  TOP_TIER_COMPETENCY_MAP_AR,
  TRACK_LABELS_AR,
} from './sreDevData.ar';

export { PROGRESS_LEDGER, getLedgerItem };

export type SourceType = 'original' | 'extension' | 'future';

export type LearningDepth = 'Hands-on' | 'Understand' | 'Awareness' | 'Deferred';

export type RoadmapTrack = 'Track A: Original Roadmap' | 'Track B: SRE Dev Extension';

export type ProgressStatus =
  | 'Not Started'
  | 'In Progress'
  | 'Studied'
  | 'Quiz Completed'
  | 'Reviewed'
  | 'Completed'
  | 'Needs Review'
  | 'Blocked'
  | 'Planned'
  | 'Not Applicable';

/** Derive the extension status from all relevant Track B items, not one lab. */
function deriveTrackBModuleStatus(moduleNum: number): ProgressStatus {
  const prefixIds = [`ext-${moduleNum}-`, `m${moduleNum}-`];
  const relevant = PROGRESS_LEDGER.items.filter(
    (item) =>
      item.track !== 'Track A: Original Roadmap' &&
      (prefixIds.some((prefix) => item.id.startsWith(prefix)) || item.id === `lab-m${moduleNum}`),
  );
  if (relevant.length === 0) return 'Not Started';
  const statuses = relevant.map((item) => item.status);
  if (statuses.includes('Blocked')) return 'Blocked';
  if (statuses.includes('In Progress')) return 'In Progress';
  if (statuses.includes('Needs Review')) return 'Needs Review';
  if (statuses.every((status) => status === 'Completed')) return 'Completed';
  if (statuses.includes('Studied') || statuses.includes('Quiz Completed')) return 'Studied';
  if (statuses.includes('Not Started')) return 'In Progress';
  return 'Not Started';
}

export type CapabilityLevel =
  | 'Understand'
  | 'Implement'
  | 'Operate'
  | 'Troubleshoot'
  | 'Optimize';

export type ActivityStage =
  | 'Watched'
  | 'Read'
  | 'Discussed'
  | 'Practised with Guidance'
  | 'Implemented Independently'
  | 'Tested'
  | 'Operated'
  | 'Troubleshot'
  | 'Demonstrated in a Project';

export const BASELINE_DATE = PROGRESS_LEDGER.last_updated;

export const GOVERNING_STANDARD =
  'Success is measured not by how many technologies were watched or listed, but by our ability to understand, build, operate, secure, and troubleshoot systems, justify engineering decisions, and prove every claim with reviewable evidence.';

export const ENGINEERING_PRINCIPLE = 'Make it work -> Make it right -> Make it fast';

export const CAREER_SEQUENCE_DIRECTIVE =
  'Core Engineering (Modules 1-7) -> Employability (Evidence Gates) -> Platform Engineering -> Advanced SRE / Platform Capabilities -> AI Platform Engineering -> AI Infrastructure Architecture';

export interface DimensionStatusItem {
  dimension: string;
  whatItMeasures: string;
  currentState: string;
  strictRule: string;
}

export const FIVE_DIMENSION_PROGRESS_MODEL: DimensionStatusItem[] = [
  {
    dimension: '1. Roadmap Content Status (Site Only)',
    whatItMeasures: 'Documentation & tool additions merged into this local Docusaurus clone',
    currentState: 'P0 Done · P1-A Done (M3-M4, Career/Platform/AI-Era) · P1-B Done (M5-M7, HiveBox P5-7, Capstone, 9-Area Map) · P2 Done (AI Infra Stages A-D & Cloud Sec/FinOps)',
    strictRule: 'Site completion (P0/P1/P2 Done) proves ONLY that curriculum pages & rubrics exist — it NEVER closes any learning module.',
  },
  {
    dimension: '2. Learning Progress (Track A — Official Original)',
    whatItMeasures: 'Official Dynamic DevOps Roadmap requirements (Modules 1-7, Official Quizzes, HiveBox Phases 1-7, Official Interviews)',
    currentState: 'M1: Completed (7/7 Official, Quiz, Interview, Lab, HiveBox P1) · M2: In Progress (2/8 Reviewed, 8/8 Studied, 111/111 Subtopics) · M3-M7: Not Started · HiveBox P2: Completed (CLI)',
    strictRule: 'Measured strictly against official devopsroadmap.io deliverables without attributing Track B extensions as official blockers.',
  },
  {
    dimension: '3. Engineering Readiness (Track B — SRE Dev Standard)',
    whatItMeasures: 'Practical operational extensions (API/HTTP flow, 6 Python libs, 8 RCA scenarios, CI gitleaks/Trivy, ADRs, SRE drills)',
    currentState: 'M1 Extension 1.1: Needs Review · M2 Python Libraries Coursework: Completed · M2 Integrated Practical Lab: Completed (10/10 tests; healthy runtime) · Remaining M2 operational drills and extensions: In Progress · M3-M7 Extensions: Not Started',
    strictRule: 'Track B Extensions stay independent of Original Module closure, while personal job-readiness requires passing BOTH Track A and Track B Essential.',
  },
  {
    dimension: '4. Skill Mastery & Practical Evidence',
    whatItMeasures: 'Independent execution across Understand -> Implement -> Operate -> Troubleshoot -> Optimize',
    currentState: 'Verified artifacts only: Git PRs, CI logs, pytest failure runs, RHEL LVM & Docker outputs',
    strictRule: 'Watching videos or reading tutorials is an input activity, NEVER evidence of Completed mastery.',
  },
  {
    dimension: '5. Production Experience',
    whatItMeasures: 'Operating live systems with real production users, incidents, SLAs, and business impact',
    currentState: '0 years (pre-production portfolio & structured labs baseline)',
    strictRule: 'Explicitly separated from lab projects on every CV, LinkedIn profile, and interview answer.',
  },
];

export interface ModuleProgressItem {
  id: number;
  title: string;
  route: string;
  source: SourceType;
  status: ProgressStatus;
  trackBOperationalStatus: ProgressStatus;
  targetCapability: CapabilityLevel;
  lastReviewed: string;
  evidenceSummary: string;
  caveat: string;
  nextAction: string;
}

export const CORE_MODULE_PROGRESS: ModuleProgressItem[] = [
  {
    id: 1,
    title: 'Module 1: Welcome to the DevOps World',
    route: '/foundations/module-01',
    source: 'original',
    status: syncLedgerStatus('module-01', 'Completed'),
    trackBOperationalStatus: deriveTrackBModuleStatus(1),
    targetCapability: 'Understand',
    lastReviewed: syncLedgerUpdated('module-01', BASELINE_DATE),
    evidenceSummary:
      'Original Module 1 Completed: Sections 1.1–1.7, Module Quiz, Interview Questions, AI-Era Practical Lab, and HiveBox Phase 1 confirmed closed.',
    caveat:
      'SRE Dev Extension 1.1 remains Needs Review in Track B independently; HiveBox Phase 1 repository fork=false governance note remains Needs Review without blocking Module 1.',
    nextAction: 'Module 1 Original Roadmap closed. Clear Extension 1.1 Adaptive Assessment review in parallel while closing Module 2.',
  },
  {
    id: 2,
    title: 'Module 2: Basics - DevOps Core',
    route: '/foundations/module-02',
    source: 'original',
    status: syncLedgerStatus('module-02', 'In Progress'),
    trackBOperationalStatus: deriveTrackBModuleStatus(2),
    targetCapability: 'Implement',
    lastReviewed: syncLedgerUpdated('module-02', BASELINE_DATE),
    evidenceSummary:
      'Subtopic Tracker: 111/111 checked across 2.1–2.8 (8/8 Studied, 2/8 Completed/Reviewed: 2.2 & 2.3). Python DevOps Libraries coursework and integrated practical lab Completed (10/10 tests); HiveBox Phase 2 CLI Completed.',
    caveat:
      '111/111 subtopic coverage reflects Studied coverage ONLY — NOT independent mastery. Adaptive Section Assessments (2.1, 2.4–2.8), Official Module Quiz, Interview Questions, and remaining RCA/Bash/Inspector operational drills remain open. The Python libraries integrated lab is Completed and is not a pending action.',
    nextAction:
      'Continue with the Python Fundamentals (2.1) adaptive review and practical recall; then complete the remaining 2.4–2.8 section reviews, Track B operational drills, and finally the official Module 2 Quiz and Interview Questions.',
  },
  {
    id: 3,
    title: 'Module 3: Start - Laying the Base',
    route: '/foundations/module-03',
    source: 'original',
    status: syncLedgerStatus('module-03', 'Not Started'),
    trackBOperationalStatus: syncLedgerStatus('module-03', 'Not Started'),
    targetCapability: 'Implement',
    lastReviewed: syncLedgerUpdated('module-03', BASELINE_DATE),
    evidenceSummary: 'Not started in learning progress (P1-A updated guidance on FastAPI/pytest, Ruff, gitleaks, Trivy, and ADRs).',
    caveat: 'Gated behind evidenced closure of Module 2 Track A + Track B Essential.',
    nextAction: 'Starts only after Gate R0 / Module 2 closure proofs pass.',
  },
  {
    id: 4,
    title: 'Module 4: Expand - Constructing a Shell',
    route: '/foundations/module-04',
    source: 'original',
    status: syncLedgerStatus('module-04', 'Not Started'),
    trackBOperationalStatus: syncLedgerStatus('module-04', 'Not Started'),
    targetCapability: 'Operate',
    lastReviewed: syncLedgerUpdated('module-04', BASELINE_DATE),
    evidenceSummary: 'Not started in learning progress (P1-A added Networking bridge, K8s debug drills, Prometheus/Grafana Telemetry, Trivy config, and Cost-Aware rules).',
    caveat: 'Prior theoretical AWS CLF-C02 exposure does not count as Module 4 cloud networking/Kubernetes completion.',
    nextAction: 'Queued after Module 3 and HiveBox Phase 3 (Gate R1).',
  },
  {
    id: 5,
    title: 'Module 5: Transform - Finishing the Structure',
    route: '/foundations/module-05',
    source: 'original',
    status: syncLedgerStatus('module-05', 'Not Started'),
    trackBOperationalStatus: syncLedgerStatus('module-05', 'Not Started'),
    targetCapability: 'Operate',
    lastReviewed: syncLedgerUpdated('module-05', BASELINE_DATE),
    evidenceSummary: 'Not started in learning progress (P1-B added Terraform remote state/PR plan, AWS Budget teardown, dependency-aware /readyz, Loki+trace_id, ADRs #4-#5).',
    caveat: 'No verified independent Terraform or Kubernetes integration evidence yet.',
    nextAction: 'Queued after Gate R2 / Module 4.',
  },
  {
    id: 6,
    title: 'Module 6: Optimize - Keep Improving',
    route: '/foundations/module-06',
    source: 'original',
    status: syncLedgerStatus('module-06', 'Not Started'),
    trackBOperationalStatus: syncLedgerStatus('module-06', 'Not Started'),
    targetCapability: 'Troubleshoot',
    lastReviewed: syncLedgerUpdated('module-06', BASELINE_DATE),
    evidenceSummary: 'Not started in learning progress (P1-B added SLIs/SLOs/Error Budgets, Blameless Postmortems, k6 perf, Argo CD+Kyverno+Cosign, DR Backup/Restore, Go/MCP conceptual intro).',
    caveat: 'Queued after Module 5.',
    nextAction: 'Queued after Gate R3 / Module 5.',
  },
  {
    id: 7,
    title: 'Module 7: Capstone Project',
    route: '/foundations/module-07',
    source: 'original',
    status: syncLedgerStatus('module-07', 'Not Started'),
    trackBOperationalStatus: syncLedgerStatus('module-07', 'Not Started'),
    targetCapability: 'Optimize',
    lastReviewed: syncLedgerUpdated('module-07', BASELINE_DATE),
    evidenceSummary: 'Not started in learning progress (P1-B finalized full 11-deliverable Standalone Platform Capstone spec & Gate R5 pass/fail rubric).',
    caveat: 'Distinct from HiveBox Phases 1-6; serves as mandatory practical Gate R5 before Post-M7 AI Infrastructure specialization.',
    nextAction: 'Planned final Core Engineering gate.',
  },
];

export interface Module2TopicItem {
  topic: string;
  classification: 'Track A: Official Module 2' | 'Track B: Required SRE Dev Practice' | 'Track B: SRE Dev Extension';
  status: ProgressStatus;
  activityLevel: ActivityStage[];
  targetCapability: CapabilityLevel;
  evidenceOrGap: string;
}

export const MODULE_2_DETAILED_STATUS: Module2TopicItem[] = [
  {
    topic: '2.1 Code - Python Fundamentals (14/14 subtopics checked)',
    classification: 'Track A: Official Module 2',
    status: syncLedgerStatus('sec-2-1', 'Studied'),
    activityLevel: ['Watched', 'Read'],
    targetCapability: 'Implement',
    evidenceOrGap: '14/14 subtopics marked Studied in M2 tracker PDF; needs Adaptive Section Assessment (≥90%) + answer review before Reviewed/Completed.',
  },
  {
    topic: '2.2 Code - Common Development Tools (10/10 subtopics checked)',
    classification: 'Track A: Official Module 2',
    status: syncLedgerStatus('sec-2-2', 'Completed'),
    activityLevel: ['Implemented Independently', 'Demonstrated in a Project'],
    targetCapability: 'Implement',
    evidenceOrGap: '10/10 subtopics checked; VS Code editor, Python extension, and development tooling verified in HiveBox PRs.',
  },
  {
    topic: '2.3 Code - Git Basics (18/18 subtopics checked)',
    classification: 'Track A: Official Module 2',
    status: syncLedgerStatus('sec-2-3', 'Completed'),
    activityLevel: ['Implemented Independently', 'Demonstrated in a Project'],
    targetCapability: 'Implement',
    evidenceOrGap: '18/18 subtopics checked; branching, PR workflow (#25, #27), merge conflicts, rebase basics, and main branch protection verified.',
  },
  {
    topic: '2.4 Operating System - Linux Fundamentals (13/13 subtopics checked)',
    classification: 'Track A: Official Module 2',
    status: syncLedgerStatus('sec-2-4', 'Studied'),
    activityLevel: ['Watched', 'Practised with Guidance'],
    targetCapability: 'Operate',
    evidenceOrGap: '13/13 subtopics marked Studied in M2 tracker PDF (RH124/RH134 storage work); needs Adaptive Section Assessment (≥90%) + independent recall review.',
  },
  {
    topic: '2.5 Operating System - Common Tools and Commands (14/14 subtopics checked)',
    classification: 'Track A: Official Module 2',
    status: syncLedgerStatus('sec-2-5', 'Studied'),
    activityLevel: ['Watched', 'Practised with Guidance'],
    targetCapability: 'Troubleshoot',
    evidenceOrGap: '14/14 subtopics marked Studied in M2 tracker PDF; needs Adaptive Section Assessment (≥90%) + independent CLI recall review.',
  },
  {
    topic: '2.6 Operating System - Bash Scripting Basics (15/15 subtopics checked)',
    classification: 'Track A: Official Module 2',
    status: syncLedgerStatus('sec-2-6', 'Studied'),
    activityLevel: ['Watched', 'Read'],
    targetCapability: 'Implement',
    evidenceOrGap: '15/15 subtopics marked Studied in M2 tracker PDF; needs Adaptive Section Assessment (≥90%) + Shell Scripts hands-on review.',
  },
  {
    topic: '2.7 Containers - Docker Fundamentals (16/16 subtopics checked)',
    classification: 'Track A: Official Module 2',
    status: syncLedgerStatus('sec-2-7', 'Studied'),
    activityLevel: ['Watched', 'Operated'],
    targetCapability: 'Operate',
    evidenceOrGap: '16/16 subtopics marked Studied in M2 tracker PDF + used in HiveBox Phase 2; needs Adaptive Section Assessment (≥90%) + independent fundamentals review.',
  },
  {
    topic: '2.8 Containers - Docker CLI Basics (11/11 subtopics checked)',
    classification: 'Track A: Official Module 2',
    status: syncLedgerStatus('sec-2-8', 'Studied'),
    activityLevel: ['Watched', 'Operated'],
    targetCapability: 'Operate',
    evidenceOrGap: '11/11 subtopics marked Studied in M2 tracker PDF + container run in HiveBox Phase 2 (PR #6); needs Adaptive Section Assessment (≥90%) + CLI lifecycle recall review.',
  },
  {
    topic: 'Module 2 Quiz (Official)',
    classification: 'Track A: Official Module 2',
    status: syncLedgerStatus('quiz-m2', 'Not Started'),
    activityLevel: [],
    targetCapability: 'Understand',
    evidenceOrGap: 'Official Module 2 Quiz gated after closing Adaptive Section Assessments for Sections 2.1–2.8.',
  },
  {
    topic: 'Module 2 Interview Questions (Official)',
    classification: 'Track A: Official Module 2',
    status: syncLedgerStatus('interview-m2', 'Not Started'),
    activityLevel: [],
    targetCapability: 'Understand',
    evidenceOrGap: 'Official Module 2 Interview Questions gate required alongside Quiz and HiveBox Phase 2.',
  },
  {
    topic: 'Python DevOps Libraries Theoretical Coursework (os, json, subprocess, requests)',
    classification: 'Track B: SRE Dev Extension',
    status: syncLedgerStatus('m2-python-libs-coursework', 'Completed'),
    activityLevel: ['Watched', 'Read', 'Discussed'],
    targetCapability: 'Understand',
    evidenceOrGap:
      'Theoretical coursework closed 2026-12-12; the separate integrated practical lab was completed 2026-12-13 and is tracked independently.',
  },
  {
    topic: 'Python DevOps Libraries Integrated Practical Lab (os, json, subprocess, requests)',
    classification: 'Track B: SRE Dev Extension',
    status: syncLedgerStatus('m2-python-libs-recall', 'Completed'),
    activityLevel: ['Practised with Guidance', 'Tested'],
    targetCapability: 'Implement',
    evidenceOrGap:
      'Completed 2026-12-13: os/json/subprocess/requests integration, healthy runtime, HTTP 200, Git/Docker checks, and 10/10 unit tests passed. This lab does not claim separate venv/pip mastery.',
  },
  {
    topic: '8 Linux & Networking RCA Scenarios',
    classification: 'Track B: SRE Dev Extension',
    status: syncLedgerStatus('m2-linux-tools-rca', 'Needs Review'),
    activityLevel: ['Practised with Guidance'],
    targetCapability: 'Troubleshoot',
    evidenceOrGap: 'Supporting operational RCA scenarios on RHEL 9.8 VM.',
  },
  {
    topic: 'Bash Health Check Script on RHEL',
    classification: 'Track B: Required SRE Dev Practice',
    status: syncLedgerStatus('m2-bash-healthcheck-lab', 'Not Started'),
    activityLevel: [],
    targetCapability: 'Operate',
    evidenceOrGap: 'Supporting Track B SRE Dev practice ONLY — explicitly NOT an official requirement of Original Module 2 or HiveBox Phase 2.',
  },
  {
    topic: 'API/REST/HTTP Foundations & Operational Security Hygiene + Python System Inspector',
    classification: 'Track B: SRE Dev Extension',
    status: syncLedgerStatus('m2-api-security-inspector', 'In Progress'),
    activityLevel: ['Discussed', 'Read'],
    targetCapability: 'Understand',
    evidenceOrGap: 'Supporting Track B operational bridge ahead of Python System Inspector mini-project.',
  },
];

export const MODULE_2_CLOSURE_SEQUENCE: string[] = [
  'Python DevOps Libraries theoretical checkpoint [Track B] — Completed 2026-12-12.',
  'Python DevOps Libraries integrated practical lab (os, json, subprocess, requests) [Track B] — Completed 2026-12-13; 10/10 tests passed.',
  'Verify venv + pip environment isolation & requirements pinning independently (not claimed by the 2026-12-13 integrated lab) [Track B].',
  'Review Python Fundamentals (2.1): data types, control flow, loops, functions, and complete the adaptive section assessment [Track A].',
  'Complete KodeKloud Shell Scripts for Beginners practical labs [Track A].',
  'Build & verify Bash Health Check Script on RHEL VM (Required SRE Dev Practice, non-official) [Track B].',
  'Pass Official Linux Tools check [Track A] + diagnose 8 Linux/Networking RCA Scenarios independently [Track B].',
  'Pass Docker CLI Lifecycle Practical Check (create, run, stop, rm; Compose excluded) [Track A].',
  'Build & test Python System Inspector mini-project (safe API timeout, JSON validation, retries, exit codes) [Track B].',
  'Pass Module 2 Official Quiz & Interview Questions [Track A].',
  'Pass Evidence Gate R0 Simulation (Execute + Explain + Troubleshoot) before entering Module 3 [Track A + B].',
];

export const HIVEBOX_PHASES_BASELINE = [
  {
    phase: 'Phase 1: Kickoff & Setup',
    module: 'Module 1',
    status: syncLedgerStatus('hivebox-phase-1', 'Completed') as ProgressStatus,
    officialRequirement: 'GitHub fork of official HiveBox repo, Kanban board, PR-only workflow, docs, 3 close senseBox IDs.',
    recordedEvidence:
      'Phase 1 functional tasks completed in yossefbelal1/Hivebox: README, TODO, Project #2 Kanban board, main ruleset, PRs #25/#27, and 3 senseBox IDs verified.',
    caveat: 'Separate Governance Note (Needs Review): GitHub API reports fork: false (personal repo rather than literal fork), tracked independently from completion.',
  },
  {
    phase: 'Phase 2: Basics - Containerized CLI',
    module: 'Module 2',
    status: syncLedgerStatus('hivebox-phase-2', 'Completed') as ProgressStatus,
    officialRequirement: 'Git, VS Code, Docker, Semantic Versioning v0.0.1 printer, Dockerfile, build/run test docs via PR.',
    recordedEvidence:
      'app.py prints HiveBox App Version: v0.0.1 and exits; Dockerfile (python:3.11-slim); PR #6 merged; verified build 8/8 and container output on RHEL 9.8.',
    caveat: 'CLI output only — NOT a REST API endpoint yet. Does not close Module 2 on its own.',
  },
  {
    phase: 'Phase 3: Laying the Base (API & CI)',
    module: 'Module 3',
    status: syncLedgerStatus('hivebox-phase-3', 'Not Started') as ProgressStatus,
    officialRequirement: 'openSenseMap integration, GET /version and GET /temperature REST endpoints, unit tests, linters, CI, OpenSSF Scorecard.',
    recordedEvidence: 'Queued strictly after Module 2 + Gate R0 closure.',
    caveat: 'Track B adds Configurable Data Freshness (replacing brittle hardcoded 1-hour assumption), failure-path mocking, distinct gitleaks + Trivy CI gates, and ADRs #1-2.',
  },
  {
    phase: 'Phase 4: Expand (Kind K8s & Telemetry)',
    module: 'Module 4',
    status: syncLedgerStatus('hivebox-phase-4', 'Not Started') as ProgressStatus,
    officialRequirement: 'Kind + Ingress-Nginx, /metrics Prometheus endpoint, status logic, integration tests, GHCR CD, K8s manifests.',
    recordedEvidence: 'Queued after Phase 3.',
    caveat: 'Track B focuses on Kind + Telemetry & Freshness Grafana Dashboard, Trivy config scan, 3 injected K8s failure drills, and Cost-Aware Checklist.',
  },
  {
    phase: 'Phases 5-7: Valkey/S3, GitOps/SRE & Standalone Capstone',
    module: 'Modules 5-7',
    status: 'Not Started' as ProgressStatus,
    officialRequirement: 'Valkey cache + S3 store + /readyz + Helm/Kustomize + Terraform + Loki + GitOps/Argo CD + independent Capstone repo.',
    recordedEvidence: 'Future roadmap phases (detailed docs updated in P1-B).',
    caveat: 'Lean Scope rule rejects Backstage/Go-Operator bloat inside HiveBox; M7 builds a separate Platform/Service Capstone repo.',
  },
];

export interface CiSecurityGateSpec {
  gateName: string;
  tool: string;
  category: string;
  whatItScans: string;
  ciTrigger: string;
  passFailRule: string;
  remediationRule: string;
  moduleIntroduced: string;
}

export const CI_SECURITY_GATES: CiSecurityGateSpec[] = [
  {
    gateName: '1. Code & Dockerfile Quality Gate',
    tool: 'Ruff (+ Hadolint)',
    category: 'Lint & Hygiene',
    whatItScans: 'Python source/tests syntax, style, unused imports, plus Dockerfile instructions and non-root layer hygiene.',
    ciTrigger: 'Every Push & Pull Request (fast pre-build check).',
    passFailRule: 'Exit code 0 required: 0 Ruff lint errors and 0 high-severity Hadolint rule violations. (Pylint kept optional only for upstream compatibility).',
    remediationRule: 'Fix root formatting/layer issues cleanly; never silence security lint rules inline without justification.',
    moduleIntroduced: 'Module 3 (Track B)',
  },
  {
    gateName: '2. Secrets Detection Gate',
    tool: 'gitleaks',
    category: 'Credentials & Keys',
    whatItScans: 'Git commit history, PR diffs, and tracked repository files for API tokens, private keys, cloud credentials, and .env secrets.',
    ciTrigger: 'First security step on every PR & Push (plus optional pre-commit locally).',
    passFailRule: 'Strict Pass = 0 unapproved secret findings (exit code non-zero blocks PR merge immediately).',
    remediationRule: 'Revoke/rotate any real credential immediately before rewriting history; synthetic test fixtures require explicit .gitleaksignore rationale.',
    moduleIntroduced: 'Module 3 (Track B)',
  },
  {
    gateName: '3. Dependency & Filesystem Vulnerability Gate',
    tool: 'Trivy (trivy fs)',
    category: 'Supply Chain CVEs (Code)',
    whatItScans: 'requirements.txt / pyproject.toml dependency manifests and workspace filesystem packages for known CVEs.',
    ciTrigger: 'Runs in parallel with/after unit tests prior to image push.',
    passFailRule: 'Fail (exit-code 1) on any fixable CRITICAL CVE (--ignore-unfixed documented); surface HIGH CVEs as warnings in M3 -> fail gate in M6. Export JSON/SARIF.',
    remediationRule: 'Upgrade vulnerable dependencies to patched versions and pin releases; log explicit expiry if ignoring a non-reachable finding.',
    moduleIntroduced: 'Module 3 (Track B)',
  },
  {
    gateName: '4. Container Image Vulnerability Gate',
    tool: 'Trivy (trivy image)',
    category: 'Supply Chain CVEs (Runtime Image)',
    whatItScans: 'The complete built Docker image (base OS apt/apk packages, Python site-packages, image user metadata).',
    ciTrigger: 'Immediately after docker build and strictly BEFORE pushing image to GHCR.',
    passFailRule: 'Fail (exit-code 1) on fixable CRITICAL vulnerabilities; verify runtime user is non-root and multi-stage excludes build compilers.',
    remediationRule: 'Switch to maintained slim/distroless base tags, drop unneeded OS packages, rebuild and verify report.',
    moduleIntroduced: 'Module 3 (Track B)',
  },
  {
    gateName: '5. IaC & Kubernetes Misconfiguration Gate',
    tool: 'Trivy (trivy config)',
    category: 'Infrastructure Misconfig',
    whatItScans: 'Dockerfile, Kubernetes YAML manifests, Helm charts, and Terraform HCL files for privileged pods, hostPath mounts, missing resource limits, public buckets, or 0.0.0.0/0 rules.',
    ciTrigger: 'On PRs touching k8s/, charts/, or terraform/ (Module 4 onward).',
    passFailRule: 'Fail build on any CRITICAL or HIGH misconfiguration prior to Kind/cloud apply (consolidates checks without running Terrascan + multiple redundant scanners).',
    remediationRule: 'Harden securityContext, RBAC, and network boundaries; enforce further at admission time via Kyverno in Module 6.',
    moduleIntroduced: 'Module 4 (Track B)',
  },
];

export interface ModuleExtensionItem {
  moduleId: 3 | 4;
  item: string;
  track: RoadmapTrack;
  depth: LearningDepth;
  chosenToolOrConcept: string;
  whyChosen: string;
  requiredEvidence: string;
}

export const MODULES_3_4_SKILL_TABLE: ModuleExtensionItem[] = [
  {
    moduleId: 3,
    item: 'REST API Engineering, Persistence Concepts & Modularity (3.2 + Track B)',
    track: 'Track A: Original Roadmap',
    depth: 'Hands-on',
    chosenToolOrConcept: 'FastAPI + OpenAPI + AuthN vs AuthZ + Idempotency + Rate Limiting (429) + SQL vs NoSQL intro',
    whyChosen: 'Typed schemas, built-in OpenAPI validation, AuthZ boundaries, safe retries, and conceptual PostgreSQL vs Valkey modeling before stateful M5 work.',
    requiredEvidence: '/version & /temperature running with env config, 401/403 & 429 retry/backoff handling, and DB-choice trade-off note.',
  },
  {
    moduleId: 3,
    item: 'Unit Testing, DB/HTTP Failure Mocking & CI Caching (3.4 + Track B)',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    chosenToolOrConcept: 'pytest + HTTP/DB mocking + pip/Docker CI caching + Jenkinsfile awareness',
    whyChosen: 'Proves API handles upstream 500s, timeouts, malformed JSON, DB errors, and 429 responses cleanly while keeping CI fast and cache-safe.',
    requiredEvidence: 'Failing + passing pytest suite run locally and in GitHub Actions with fast cached builds.',
  },
  {
    moduleId: 3,
    item: 'Code Quality & Container Best Practices (3.5, 3.8)',
    track: 'Track A: Original Roadmap',
    depth: 'Hands-on',
    chosenToolOrConcept: 'Ruff + Hadolint (Pylint optional compatibility)',
    whyChosen: 'Ruff replaces slow multi-linter setups in 2026-2027 Python CI while Hadolint enforces multi-stage & non-root Dockerfile hygiene.',
    requiredEvidence: 'Green lint step on PR plus completed Docker Best Practices checklist.',
  },
  {
    moduleId: 3,
    item: 'Separated CI Security Gates (gitleaks + Trivy)',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    chosenToolOrConcept: 'gitleaks + Trivy (fs & image)',
    whyChosen: 'Single scanner consolidation (Trivy) + specialized secret history scanner (gitleaks) prevents tool bloat.',
    requiredEvidence: 'CI artifacts plus one deliberate failure/fix verification per gate.',
  },
  {
    moduleId: 3,
    item: 'Lightweight Architecture Decision Records (ADRs)',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    chosenToolOrConcept: 'Markdown ADRs (#1-2 in docs/adr/)',
    whyChosen: 'Forces justification of trade-offs (FastAPI choice, Configurable Freshness threshold) before adding tools.',
    requiredEvidence: '2 short ADRs covering Context -> Options -> Decision -> Trade-offs.',
  },
  {
    moduleId: 3,
    item: 'AI-Assisted Coding & PR Review Agents (Copilot / Claude Code)',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    chosenToolOrConcept: 'AI Draft + Mandatory CI & Diff Ownership',
    whyChosen: 'Useful accelerator only AFTER M2 manual syntax mastery; never bypasses pytest, Ruff, gitleaks, or human diff audit.',
    requiredEvidence: 'Signed PR showing human catch of edge case or security constraint.',
  },
  {
    moduleId: 4,
    item: 'Nginx HTTP Routing Bridge & Pre-Cloud System Design (Before Cloud)',
    track: 'Track B: SRE Dev Extension',
    depth: 'Understand',
    chosenToolOrConcept: 'Nginx Reverse Proxy (over FastAPI) + Stateless/SPOF/Caching/Async Queues (RabbitMQ/Kafka, DLQ)',
    whyChosen: 'Bridges M3 APIs to M4 Load Balancing via real HTTP routing first, and grounds scaling/queue trade-offs before picking Cloud services.',
    requiredEvidence: 'Nginx proxy_pass -> FastAPI test trace + sync REST vs async Queue/DLQ comparison note.',
  },
  {
    moduleId: 4,
    item: 'Cloud Networking, Manual Provisioning & K8s Signals Bridge',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    chosenToolOrConcept: 'CIDR/Subnetting, Route Tables, NAT, TLS, SG vs NACL + Manual AWS VPC/VM/S3 Teardown + SIGTERM/cgroups',
    whyChosen: 'Fixes K8s networking & cloud blind spots by manually provisioning and tearing down 1 network/compute path BEFORE Terraform IaC.',
    requiredEvidence: 'Client->Nginx/LB->Ingress->Pod trace + verified manual AWS create/verify/destroy log + 0 orphan bills.',
  },
  {
    moduleId: 4,
    item: 'Enterprise Private Cloud Context (OpenShift / OpenStack)',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    chosenToolOrConcept: 'Red Hat OpenShift & OpenStack conceptual parity with RHEL + Kind',
    whyChosen: 'Connects RHEL admin skills to enterprise telecom/banking K8s platforms without adding a second local cluster.',
    requiredEvidence: 'Short note comparing upstream Kubernetes vs OpenShift security defaults.',
  },
  {
    moduleId: 4,
    item: 'Kubernetes Core & Operational Troubleshooting (4.5 + Track B)',
    track: 'Track A: Original Roadmap',
    depth: 'Hands-on',
    chosenToolOrConcept: 'Kind + kubectl + Ingress-Nginx',
    whyChosen: 'Zero-cost reproducible local Kubernetes matching HiveBox Phase 4; probes & requests/limits enforced cleanly.',
    requiredEvidence: 'Working Deployment/Service/Ingress plus 3 injected failure RCAs (CrashLoop, Bad Selector/Port, Readiness fail).',
  },
  {
    moduleId: 4,
    item: 'Kubernetes Gateway API Transition',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    chosenToolOrConcept: 'Gateway API (Awareness of Ingress-Nginx succession)',
    whyChosen: 'Keeps Phase 4 compliant with original Ingress while building 2027 awareness without double-deploying controllers.',
    requiredEvidence: 'Conceptual comparison note (Ingress vs Gateway API role separation).',
  },
  {
    moduleId: 4,
    item: 'Observability, Golden Signals & First SLIs (4.6 + Track B)',
    track: 'Track A: Original Roadmap',
    depth: 'Hands-on',
    chosenToolOrConcept: 'Prometheus + Grafana (+ /metrics Telemetry Dashboard)',
    whyChosen: 'Appeared across 72%-88% of Platform/AI/Observability market sample; replaces passive reading with live metrics UI.',
    requiredEvidence: 'Grafana screenshot displaying latency, error rate, and HiveBox freshness age metrics.',
  },
  {
    moduleId: 4,
    item: 'IaC/Manifest Security Scanning & Cost-Aware Cloud Labs',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    chosenToolOrConcept: 'Trivy config (replaces Terrascan) + 6-Point Cost Checklist',
    whyChosen: 'Prevents surprise AWS bills (NAT Gateways, orphan EBS/LBs) before Terraform provisioning in Module 5.',
    requiredEvidence: '0 CRITICAL/HIGH misconfigs in Trivy config + filled Cost Checklist on cloud trials.',
  },
  {
    moduleId: 4,
    item: 'Local AWS Emulation (Floci/LocalStack) & AI Infra Primer',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    chosenToolOrConcept: 'CPU vs GPU concepts & optional Floci awareness',
    whyChosen: 'Builds mental model for inference latency/throughput WITHOUT pulling GPU clusters or extra emulators into M4 closure.',
    requiredEvidence: 'Short note contrasting web API bottlenecks vs LLM inference bottlenecks (optional).',
  },
];

export interface SkillDistributionItem {
  skill: string;
  domain: 'Platform' | 'SRE' | 'AI-Era' | 'AI Infra';
  stage: 'M1-M2' | 'M3-M4' | 'M5-M6' | 'M7 Capstone' | 'Post-M7 AI Infra';
  track: RoadmapTrack | 'Post-Core Specialization';
  depth: LearningDepth;
  rationale: string;
}

export const SKILL_DISTRIBUTION_CATALOG: SkillDistributionItem[] = [
  {
    skill: 'AI Uncertainty, Prompt Hygiene & Human Approval Gates',
    domain: 'AI-Era',
    stage: 'M1-M2',
    track: 'Track B: SRE Dev Extension',
    depth: 'Understand',
    rationale: 'Prevents blind copy-pasting of dangerous shell commands or leaked credentials from day 1.',
  },
  {
    skill: 'Operational Linux/Networking RCA (8 Core Failure Scenarios)',
    domain: 'SRE',
    stage: 'M1-M2',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: '100% of Cloud Ops and 88.9% of Entry/Assoc postings in our 2026-12-12 sample emphasized incident/troubleshooting.',
  },
  {
    skill: 'API Contracts (OpenAPI, AuthN/AuthZ, Idempotency, 429 Rate Limiting) & SQL/NoSQL Basics',
    domain: 'Platform',
    stage: 'M3-M4',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: 'Placed in M3 alongside FastAPI rather than overloading M2; grounds persistence and API safety without premature DB Ops sprawl.',
  },
  {
    skill: 'Nginx HTTP Routing -> Pre-Cloud System Design & Manual AWS Provisioning',
    domain: 'Platform',
    stage: 'M3-M4',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: 'Enforces HTTP routing before Load Balancing, System Design & Async Queues before Cloud Architectures, and Manual Provisioning before Terraform.',
  },
  {
    skill: 'CI Security Gates (gitleaks + Trivy) + CI Caching & ADRs',
    domain: 'Platform',
    stage: 'M3-M4',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: 'Fast cache-safe deterministic CI gates prevent bloated pipelines while enforcing supply-chain hygiene early.',
  },
  {
    skill: 'AI Coding & Test Generation Agents (Above CI Gate)',
    domain: 'AI-Era',
    stage: 'M3-M4',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    rationale: 'Only useful after manual M2 Python mastery; Ruff + pytest + gitleaks validate every drafted diff.',
  },
  {
    skill: 'Prometheus, Grafana, Golden Signals & Initial SLIs',
    domain: 'SRE',
    stage: 'M3-M4',
    track: 'Track A: Original Roadmap',
    depth: 'Hands-on',
    rationale: 'Bridges abstract 3-pillars reading into real telemetry inside HiveBox Phase 4.',
  },
  {
    skill: 'Gateway API & Local Cloud Emulators (Floci)',
    domain: 'Platform',
    stage: 'M3-M4',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    rationale: 'Know migration path and fallback options without complicating Kind + Ingress-Nginx M4 deliverables.',
  },
  {
    skill: 'Terraform Modules + Remote State + Secrets Hygiene + Helm/Kustomize',
    domain: 'Platform',
    stage: 'M5-M6',
    track: 'Track A: Original Roadmap',
    depth: 'Hands-on',
    rationale: 'Single IaC (Terraform) and packaging stack (Helm/Kustomize) yields maximum 2027 employability.',
  },
  {
    skill: 'KMS Encryption, Distributed Systems (CAP/Replication/Partitioning) & OpenTelemetry Concepts',
    domain: 'SRE',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Understand',
    rationale: 'Encrypts Terraform remote state/S3 via KMS, adds conceptual Distributed Systems before stateful K8s, and bridges Loki trace_id to OTel spans.',
  },
  {
    skill: 'Ansible vs Terraform, Multi-Cloud Parity (AWS/GCP/Azure) & Serverless Trade-offs',
    domain: 'Platform',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Understand',
    rationale: 'Teaches Serverless strictly after Compute/Net/Storage and clarifies OS config vs Infra provisioning without 3x duplicate cloud labs.',
  },
  {
    skill: 'OpenTofu, Pulumi & Istio Service Mesh (mTLS / Traffic Splitting)',
    domain: 'Platform',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    rationale: 'Conceptual clarity after Ingress/Gateway API without stalling Core progress on multi-mesh or duplicate IaC engines.',
  },
  {
    skill: 'Argo CD GitOps + Kyverno Policy-as-Code + Multi-Tenancy Guardrails',
    domain: 'Platform',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: 'Turns DevOps fundamentals into genuine Platform guardrails (RBAC, NetworkPolicy, Kyverno, non-root admission).',
  },
  {
    skill: 'SLIs/SLOs/Error Budget Math, Incident Lifecycle, Blameless Postmortems & DR Drills',
    domain: 'SRE',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: 'Closes the original M6 SRE omission with explicit error-budget burn freeze math and timed recovery verification.',
  },
  {
    skill: 'OpenCost / Karpenter / Crossplane / Backstage IDP Portals / Argo Rollouts',
    domain: 'Platform',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    rationale: 'Zero mandatory lab bloat during Core; chosen optionally in Capstone or early career Platform Engineer expansion.',
  },
  {
    skill: 'Monitoring-First AIOps/MCP, CI-First MLOps & LLM-First RAG Concepts',
    domain: 'AI-Era',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    rationale: 'Deferred until Logs/Metrics/Traces/SLOs/CI exist; conceptual foundations only inside Core, keeping full builds Post-M7.',
  },
  {
    skill: 'Standalone Platform Capstone (Golden Path + Full ADRs + SLO + DR)',
    domain: 'Platform',
    stage: 'M7 Capstone',
    track: 'Track A: Original Roadmap',
    depth: 'Hands-on',
    rationale: 'Mandatory Gate R5 closing Core Engineering before any AI Infrastructure Specialization.',
  },
  {
    skill: 'vLLM / Triton Inference, NVIDIA GPU Operator, MIG, DCGM Exporter',
    domain: 'AI Infra',
    stage: 'Post-M7 AI Infra',
    track: 'Post-Core Specialization',
    depth: 'Deferred',
    rationale: 'Requires strong Linux, K8s scheduling, Networking, IaC, and Prometheus first (Post-Gate R5 only).',
  },
  {
    skill: 'Distributed AI Fabrics (RDMA, RoCEv2, InfiniBand) & AI Gateways / Token FinOps',
    domain: 'AI Infra',
    stage: 'Post-M7 AI Infra',
    track: 'Post-Core Specialization',
    depth: 'Deferred',
    rationale: 'Staff/Architect-tier specialization grounded in Cost/1M Tokens and data sensitivity routing (Stages C-D).',
  },
];

export interface HiveBoxPhaseSpec {
  phase: string;
  module: string;
  status: ProgressStatus;
  scopeStage: 'P0 Baseline' | 'P1-A Detailed' | 'P1-B Completed';
  matchedSkills: string[];
  functionalRequirements: string[];
  acceptanceCriteria: string[];
  passAndFailureTests: { pass: string; fail: string };
  reviewableEvidence: string[];
  excludedTools: string[];
}

export const HIVEBOX_ENGINEERING_SPECS: HiveBoxPhaseSpec[] = [
  {
    phase: 'Phase 1: Kickoff & Repository Governance',
    module: 'Module 1',
    status: syncLedgerStatus('hivebox-phase-1', 'Needs Review'),
    scopeStage: 'P0 Baseline',
    matchedSkills: ['Git branching & PRs', 'Kanban project planning', 'Markdown technical docs'],
    functionalRequirements: [
      'Initialize project repository, README, TODO roadmap, Kanban board, main branch PR protection, and select 3 adjacent openSenseMap senseBox IDs.',
    ],
    acceptanceCriteria: [
      'Direct push to main blocked by ruleset.',
      'Kanban cards linked to documented PRs.',
      'Explicit resolution recorded for fork: false vs original repo structure.',
    ],
    passAndFailureTests: {
      pass: 'PR #25 and PR #27 merged cleanly with board trace.',
      fail: 'Attempting unreviewed direct push to main rejected by branch rules.',
    },
    reviewableEvidence: ['yossefbelal1/Hivebox', 'Project #2 Kanban', 'PR #25 & PR #27'],
    excludedTools: ['Python API code', 'Dockerfiles', 'CI scanners'],
  },
  {
    phase: 'Phase 2: Containerized CLI (v0.0.1)',
    module: 'Module 2',
    status: syncLedgerStatus('hivebox-phase-2', 'Completed'),
    scopeStage: 'P0 Baseline',
    matchedSkills: ['Basic Python script', 'Semantic Versioning', 'Dockerfile & Docker CLI'],
    functionalRequirements: [
      'Containerized CLI prints HiveBox App Version: v0.0.1 cleanly and exits 0.',
    ],
    acceptanceCriteria: [
      'docker build completes cleanly without host contamination.',
      'Container execution prints expected version string and exits cleanly.',
    ],
    passAndFailureTests: {
      pass: 'docker run --rm hivebox:v0.0.1 outputs v0.0.1 (exit 0) on RHEL 9.8.',
      fail: 'Verify container clean teardown (--rm) and inspect exit behavior.',
    },
    reviewableEvidence: ['PR #6 merged', 'Docker 8/8 build log on RHEL 9.8'],
    excludedTools: ['FastAPI/Flask', 'Kubernetes', 'Valkey', 'CI security tools'],
  },
  {
    phase: 'Phase 3: Minimal REST API, Configurable Freshness & CI Security Gates',
    module: 'Module 3',
    status: syncLedgerStatus('hivebox-phase-3', 'Not Started'),
    scopeStage: 'P1-A Detailed',
    matchedSkills: ['Python HTTP requests & error handling', 'FastAPI REST JSON', 'pytest mocking', 'Ruff + Hadolint', 'gitleaks + Trivy (fs/image)', 'Lightweight ADRs'],
    functionalRequirements: [
      'Serve GET /version returning deployed app version JSON.',
      'Serve GET /temperature fetching configured 3 senseBox sensors, calculating average Celsius temperature, and surfacing explicit freshness metadata using a CONFIGURABLE freshness threshold (FRESHNESS_MAX_AGE_SECONDS) rather than a brittle hardcoded 1-hour failure.',
    ],
    acceptanceCriteria: [
      'API never hangs indefinitely (explicit HTTP timeouts set on upstream calls).',
      'Stale sensors emit freshness_status: "stale" with age metadata clearly rather than faking healthy fresh data.',
      'GitHub Actions runs separated gates: Ruff+Hadolint, pytest, gitleaks, Trivy fs, Docker build, Trivy image.',
    ],
    passAndFailureTests: {
      pass: 'Mocked 200 responses within freshness window return accurate average + status "fresh".',
      fail: 'Simulate: (1) upstream timeout/500 -> graceful 502/503, (2) sensor data older than threshold -> flagged stale, (3) malformed JSON -> handled cleanly, (4) deliberate test branch leak caught by gitleaks and fixable CRITICAL CVE caught by Trivy.',
    },
    reviewableEvidence: ['Green GitHub Actions run with SARIF/JSON artifacts', 'pytest output (happy + failure cases)', 'ADR #1 (FastAPI & Configurable Freshness) + ADR #2 (gitleaks vs Trivy)'],
    excludedTools: ['Kubernetes / Kind', 'Valkey', 'MinIO', 'Prometheus/Grafana', 'Terraform'],
  },
  {
    phase: 'Phase 4: Kind Kubernetes Deployment & Telemetry Dashboard MVP',
    module: 'Module 4',
    status: syncLedgerStatus('hivebox-phase-4', 'Not Started'),
    scopeStage: 'P1-A Detailed',
    matchedSkills: ['Cloud/K8s Networking', 'Kind + kubectl', 'Probes & Requests/Limits', 'Prometheus + Grafana', 'Trivy config', 'GHCR CD'],
    functionalRequirements: [
      'Deploy HiveBox API on local Kind cluster with Deployment, Service, Ingress-Nginx, livenessProbe, readinessProbe, and configurable env vars.',
      'Expose /metrics for Prometheus scraping and add temperature status tiers (<10 Too Cold, 11-36 Good, >37 Too Hot) + Grafana Operational Telemetry & Freshness panel.',
    ],
    acceptanceCriteria: [
      'Application reachable through Ingress without NodePort hacks.',
      'Pods enforce non-zero CPU/Memory requests and limits.',
      'Grafana displays request rate, error rate (4xx/5xx), latency, and openSenseMap data freshness state.',
      'Trivy config reports 0 CRITICAL/HIGH manifest misconfigurations; CD pushes versioned image to GHCR.',
    ],
    passAndFailureTests: {
      pass: 'GET /temperature & /metrics succeed through Ingress and populate Grafana dashboard.',
      fail: 'Execute and document 3 manual failure injections: (1) CrashLoopBackOff bad env/cmd, (2) broken Service label selector causing Ingress 503, (3) failing readiness probe removing Pod endpoints without dropping cluster.',
    },
    reviewableEvidence: ['Kind & K8s manifests + Trivy config scan log', 'Grafana Telemetry screenshot', '3 K8s Failure RCA notes + ADR #3 + Cost-Aware Checklist'],
    excludedTools: ['Valkey', 'MinIO', 'Argo CD', 'Kyverno', 'Terraform cluster'],
  },
  {
    phase: 'Phase 5: IaC Provisioning, Stateful Cache/Store & Structured Logs',
    module: 'Module 5',
    status: syncLedgerStatus('hivebox-phase-5', 'Not Started'),
    scopeStage: 'P1-B Completed',
    matchedSkills: ['Terraform Remote State + Plan-in-PR', 'AWS Budget & Cost Teardown', 'Helm + Kustomize', 'Secrets Hygiene', 'Valkey + S3-Compatible Store', 'Grafana Alloy + Loki (trace_id)'],
    functionalRequirements: [
      'Provision base cloud VPC, IAM least-privilege roles, and S3 remote state cleanly via modular Terraform with PR plan checks.',
      'Integrate Valkey cache + S3-compatible store into HiveBox API with dependency-aware GET /readyz (503 if cache/store unreachable or stale >2 cycles) + correlation trace_id across JSON logs.',
    ],
    acceptanceCriteria: [
      'Zero plaintext secrets in Git, Helm values, or container layers.',
      'Structured JSON logs include trace_id, route, status_code, and dependency latency ingested by Grafana Loki.',
      'Terraform clean apply + verified safe destroy with AWS Budget Alert enabled.',
    ],
    passAndFailureTests: {
      pass: 'GET /readyz returns 200 OK when Valkey, S3 store, and >=50%+1 senseBoxes respond cleanly.',
      fail: 'Kill Valkey or break S3 credentials -> verify /readyz immediately returns 503 while /healthz stays separated, trace_id isolates failure in Loki, and clean destroy leaves 0 orphan NAT/LB charges.',
    },
    reviewableEvidence: ['Terraform Plan/Apply/Destroy + Budget logs', 'Helm + Kustomize overlays', 'Loki trace_id failure query screenshot', 'ADR #4 & ADR #5'],
    excludedTools: ['Pulumi + OpenTofu dual-coding', 'Multi-cluster service mesh', 'Custom Go Operators'],
  },
  {
    phase: 'Phase 6: GitOps Delivery, Policy Guardrails, SLOs & DR Drill',
    module: 'Module 6',
    status: syncLedgerStatus('hivebox-phase-6', 'Not Started'),
    scopeStage: 'P1-B Completed',
    matchedSkills: ['Argo CD Pull GitOps', 'Kyverno Admission Policy', 'NetworkPolicy Soft Multi-Tenancy', 'Cosign + SBOM', 'SLIs/SLOs + k6 Load Test', 'Backup/Restore DR + Blameless Postmortem'],
    functionalRequirements: [
      'Transition deployments to Argo CD Pull GitOps managing staging/prod Kustomize overlays declaratively.',
      'Enforce Supply-Chain controls (Cosign image signing + SBOM + Dependabot), 2-3 Kyverno admission policies, default-deny NetworkPolicy, SLIs/SLOs with burn alerts, k6 load baseline, and 1 timed Backup/Restore drill.',
    ],
    acceptanceCriteria: [
      'Argo CD reverses manual out-of-band kubectl drift automatically or cleanly flags out-of-sync.',
      'Kyverno rejects privileged or root pods at admission time; NetworkPolicy blocks unintended namespace egress.',
      'Documented Blameless Postmortem following real injected outage/DR restore measuring actual RTO & RPO.',
    ],
    passAndFailureTests: {
      pass: 'Argo CD sync green + k6 baseline meets p95 latency & 99.x% availability SLO.',
      fail: '(1) Apply non-compliant root pod -> rejected by Kyverno; (2) Manually edit live deployment -> caught by Argo CD; (3) Corrupt/wipe state -> restore cleanly within measured RTO/RPO + write Postmortem.',
    },
    reviewableEvidence: ['Argo CD & Kyverno enforcement logs', 'Cosign verify + SBOM artifact', 'SLO dashboard + k6 report', 'Timed DR Drill + Blameless Postmortem'],
    excludedTools: ['Full Backstage IDP inside HiveBox', 'Custom Go Kubernetes Operator', 'GPU/LLM serving in HiveBox'],
  },
  {
    phase: 'Phase 7: Graduation Capstone Transition (Standalone Repo Rule)',
    module: 'Module 7',
    status: syncLedgerStatus('hivebox-phase-7', 'Not Started'),
    scopeStage: 'P1-B Completed',
    matchedSkills: ['End-to-End Platform Architecture', '3-5 ADRs & Threat Model', 'Full GitOps + SRE + Security + FinOps Synthesis'],
    functionalRequirements: [
      'Execute Module 7 OUTSIDE HiveBox in a dedicated standalone repository to prove independent architecture & transferability across all 11 capstone deliverables.',
    ],
    acceptanceCriteria: [
      'All 11 Capstone deliverables verified end-to-end (Architecture, ADRs, Terraform, K8s, CI+Argo CD, Supply Chain, SLOs, Chaos/Failure Injection, Backup/DR, k6+FinOps, Presentation).',
    ],
    passAndFailureTests: {
      pass: 'Clean standalone reproduction from zero to observed SLOs via IaC + GitOps.',
      fail: 'Pass live fault-injection, Kyverno security audit, and DR recovery using own written Runbooks under review.',
    },
    reviewableEvidence: ['Standalone Module 7 Capstone Repo', 'Passed Gate R5 Rubric -> Unlocks Post-M7 AI Infrastructure'],
    excludedTools: ['HiveBox codebase dependency (must be standalone)'],
  },
];

export interface EvidenceGateItem {
  gateId: 'Gate R0' | 'Gate R1' | 'Gate R2' | 'Gate R3' | 'Gate R4' | 'Gate R5';
  title: string;
  targetRoles: string[];
  applicationWindow: string;
  executeCheck: string;
  explainCheck: string;
  troubleshootCheck: string;
  requiredArtifacts: string[];
}

export const EVIDENCE_GATES_CAREER: EvidenceGateItem[] = [
  {
    gateId: 'Gate R0',
    title: 'Foundation Operations & CLI/Script Hygiene',
    targetRoles: ['Junior Linux Administrator', 'Cloud Operations Trainee', 'IT / DevOps Intern'],
    applicationWindow: 'ATS CV v0.5 & GitHub Portfolio Setup',
    executeCheck: 'Write safe Bash & Python operational scripts using venv, env vars, subprocess list args, explicit HTTP timeouts, and exit codes + run Docker CLI lifecycle.',
    explainCheck: 'Walk through a Client -> DNS -> TCP/TLS -> HTTP -> JSON failure path and explain Linux permissions/LVM mounts without memorizing flags.',
    troubleshootCheck: 'Independently diagnose and fix all 8 Linux/Network RCA scenarios (systemd, high CPU/RAM, 100% disk/inodes, DNS failure, port ss/firewall, DB unreachable, permission denied, bash exit codes).',
    requiredArtifacts: ['Python System Inspector repo with error tests', 'HiveBox Phase 2 CLI v0.0.1', '8 documented RCA diagnostic walkthroughs', 'ATS CV v0.5'],
  },
  {
    gateId: 'Gate R1',
    title: 'Software Delivery, API Reliability & CI Security Gates',
    targetRoles: ['Junior DevOps Engineer', 'Build & Release Support Engineer'],
    applicationWindow: 'Launch Weekly Targeted Job Applications (Egypt / MENA / Selected Remote)',
    executeCheck: 'Build multi-stage non-root FastAPI service, unit-test failure paths with mocks, run GitHub Actions with Ruff, Hadolint, gitleaks, and Trivy fs/image.',
    explainCheck: 'Differentiate gitleaks (git secrets) vs Trivy (CVEs) vs linting; justify ADR decisions and configurable sensor freshness logic.',
    troubleshootCheck: 'Intentionally break and recover (a) upstream 503/timeout handling in pytest, (b) secret commit blocked by gitleaks, and (c) CRITICAL CVE image failure caught by Trivy.',
    requiredArtifacts: ['HiveBox Phase 3 repo with green CI artifacts', 'ADR #1 & ADR #2', 'ATS CV v1.0', 'Live Job Tracker + 20-JD Local Market Audit'],
  },
  {
    gateId: 'Gate R2',
    title: 'Cloud Networking, Kubernetes Operations & Telemetry',
    targetRoles: ['Junior / Associate DevOps Engineer', 'Cloud Support Engineer', 'Cloud Operations Engineer'],
    applicationWindow: 'Peak Junior / Early-Career Interview Push (2027 Core Target)',
    executeCheck: 'Deploy containerized API on Kind with Ingress, Probes, Resource Limits, GHCR CD, Trivy config scan, and live Prometheus/Grafana dashboard.',
    explainCheck: 'Trace ingress traffic from browser to Pod endpoints; explain Cloud VPC/CIDR/SG vs NACL and Golden Signals latency/error telemetry.',
    troubleshootCheck: 'Inject, isolate via kubectl logs/describe/events, and resolve 3 real K8s failures (CrashLoopBackOff, broken Service/Ingress routing, OOM/probe timeout).',
    requiredArtifacts: ['HiveBox Phase 4 Kind + Grafana Telemetry UI', '3 K8s failure RCA reports', 'Cost-Aware Lab Checklist', 'Interview Gap-Closure log'],
  },
  {
    gateId: 'Gate R3',
    title: 'Cloud Infrastructure Automation & Stateful Dependencies',
    targetRoles: ['DevOps Engineer', 'Cloud Infrastructure Engineer'],
    applicationWindow: 'Upgrade Target Roles to Cloud Infrastructure & Mid-Junior DevOps',
    executeCheck: 'Provision & safely destroy AWS Core VPC/IAM/S3 via Terraform Remote State + Plan-in-PR; operate Valkey + S3 + Helm/Kustomize without plaintext secrets.',
    explainCheck: 'Explain Terraform state locking/drift, IAM Least Privilege, Budget Alerts, secret injection boundaries, and /readyz vs /healthz.',
    troubleshootCheck: 'Trace a cascading dependency outage across API -> Valkey -> external source using Loki structured logs + trace_id correlation.',
    requiredArtifacts: ['HiveBox Phase 5 + Terraform Plan/Destroy cost proof', 'Secrets hygiene verification', 'ATS CV v2.0'],
  },
  {
    gateId: 'Gate R4',
    title: 'Platform Engineering Guardrails & SRE Operations',
    targetRoles: ['Associate Platform Engineer', 'SRE-Informed DevOps Engineer'],
    applicationWindow: 'Enter Platform Engineering Track & Global EMEA/Worldwide Remote Pools',
    executeCheck: 'Manage declarative deployments via Argo CD GitOps; enforce Kyverno admission policies, NetworkPolicies, Cosign signing, SLIs/SLOs, and k6 baseline.',
    explainCheck: 'Explain Pull GitOps vs Push CI, Error Budget freeze rules, Soft Multi-Tenancy, Kubernetes FinOps right-sizing, and Read-Only MCP boundaries.',
    troubleshootCheck: 'Execute a real Backup/Restore DR drill measuring actual RTO/RPO, reverse manual cluster drift via GitOps, and author a Blameless Postmortem.',
    requiredArtifacts: ['HiveBox Phase 6 Argo CD + Kyverno + Postmortem report', 'DR Restore Verification log', 'FinOps optimization sheet'],
  },
  {
    gateId: 'Gate R5',
    title: 'Core Platform Complete (Capstone Defense & Unlock to AI Infra)',
    targetRoles: ['Platform Engineer', 'Infrastructure Engineer -> Unlock to Senior Platform / AI Platform'],
    applicationWindow: 'Platform Engineer Portfolio Complete; Unlocks Optional Post-M7 AI Infra Stages A-D',
    executeCheck: 'Deliver an independent repository outside HiveBox combining Terraform + CI Security Gates + GitOps + Policy-as-Code + Telemetry/SLO + DR + FinOps.',
    explainCheck: 'Defend architectural trade-offs across 3-5 ADRs, threat model, failure domains, and monthly cloud cost drivers under questioning.',
    troubleshootCheck: 'Pass simulated security admission test + live service degradation recovery following own documented Runbooks.',
    requiredArtifacts: ['Independent Module 7 Capstone Repo', '3-5 ADRs + Threat Model + FinOps Sheet', 'ATS CV v3.0', 'Official Unlock to AI Infrastructure Track'],
  },
];

export const MARKET_RESEARCH_SNAPSHOT_2026_12_12 = {
  pulledDate: '2026-12-12',
  classification:
    'Purposive, non-probability exploratory market sample — NOT a statistically representative census of Egypt or global tech markets.',
  rawPooled: 707,
  archivedRawRecords: 665,
  rawJobSpySavedBatches: 442,
  archivedPublicRemoteRows: 223,
  sessionOnlyNonArchivedRecords: 67,
  sessionOnlyCleanHits: 6,
  cleanDedupedDomainRows: 171,
  preservedUrlAuditedCleanRows: 166,
  preservedUrlWithDescriptions: 150,
  fullDescriptionsAnalyzed: 155,
  baytEmptyDescriptionRowsExcluded: 16,
  excludedNoiseAndDuplicates: 536,
  denominatorReconciliation:
    'Archived reproducible inputs = 665 (442 JobSpy raw + 223 WWR/RemoteOK preserved) -> 166 URL-unique clean rows. Session-only non-archived = 67 transient RemoteOK ?tag=... RAM rows (6 clean hits) -> 166 - 1 (DigitalOcean duplicate URL) + 6 = 171 session clean rows; 171 - 16 (0-char Bayt cards) = 155 analyzed JDs.',
  boardsSucceeded: ['Indeed (multi-country)', 'Bayt (Egypt/UAE)', 'RemoteOK API', 'WeWorkRemotely DevOps RSS'],
  rateLimitNote: 'Anonymous LinkedIn batch scraping hit HTTP 429 during multi-board automation; verified company career references were cross-checked via web search.',
  manifestPath: 'static/research/2026-12-12/research_manifest_2026-12-12.json',
  archiveUrlBase: '/research/2026-12-12/',
  eligibilityBreakdown166: [
    { bucket: 'Egypt Local / Hybrid / Remote-in-Egypt', count: 25, examples: 'Thndr DevOps, Henkel Platform (IDP & K8s), SDG Group vLLM/LiteLLM, Capgemini, Vodafone VOIS, PwC Cloud Intern, DXC, Powerprozesse (100% Remote)' },
    { bucket: 'Gulf Benchmarks (UAE / Saudi Arabia — Non-Egypt)', count: 14, examples: 'Squadio MLOps (Riyadh), Avanade AIOps/LLMOps (Dubai), BlackStone AI Platform (Dubai), +1 Sharjah UAE DevOps role' },
    { bucket: 'Verified Worldwide Remote (Egypt-Eligible)', count: 1, examples: 'Jibble Group — Site Reliability Engineer (DevOps), explicit Headquarters: Worldwide' },
    { bucket: 'EMEA Remote (Requires EOR / Contractor Entity Check)', count: 2, examples: 'Abnormal — Enterprise Platform Engineer, EMEA; Ping Identity — Sr. Director SRE (verify EOR/B2B eligibility; 3 UK-city EMEA roles counted under On-site/Hybrid Outside Egypt)' },
    { bucket: 'EMEA Title/Tag Residency-Locked Trap (Excluded)', count: 1, examples: 'Keeper Security — Senior DevOps Engineer, EMEA tagged Anywhere in RSS while line 3 requires permanent Ireland residency' },
    { bucket: 'Explicitly Country/Region-Restricted Remote (US / UK / EU — Excluded)', count: 39, examples: 'Explicit Remote, US / Remote, UK / Remote, DE / USA Only / UK Only restrictions excluding Egypt' },
    { bucket: 'On-site / Hybrid Outside Egypt (US / UK / DE / India Cities — Excluded)', count: 58, examples: 'Explicit city-bound roles outside Egypt (e.g., London, Berlin, Austin, Santa Clara, India)' },
    { bucket: 'Unclassified / Region-Unspecified Remote (Excluded conservatively)', count: 26, examples: '24 WWR "Anywhere in the World" RSS items without explicit Worldwide HQ + 2 "Europe" entries lacking country/EOR details' },
  ],
  withinSampleDirectionalSignals: [
    { group: 'Non-Senior DevOps (n=48 within n=155 analyzed JDs)', findings: 'CI/CD 85.4%, Security/IAM/Secrets 85.4%, Observability 79.2%, Terraform 77.1%, Troubleshooting/SRE 66.7%, Python 62.5%, Git 60.4%, AWS 56.2%, Networking 56.2%, K8s 54.2%, Docker 52.1% vs IDP/Crossplane/Backstage 2.1% and GPU/vLLM 2.1%.' },
    { group: 'Entry / Junior / Assoc / Cloud Ops (n=9 small-sample caveat)', findings: '88.9% (8/9) stressed Troubleshooting/Incident, 77.8% Monitoring/Logging, 66.7% Python & Security, 55.6% Bash/CI-CD/Terraform; explicit Junior/Assoc titles were only 4.7% (8/171) of domain hits.' },
    { group: 'Platform Engineering (n=29 within n=155 analyzed JDs)', findings: 'Security/IAM/Secrets surged to 96.6%, GitOps/Argo CD rose to 37.9%, Go reached 44.8%, and IDP/Self-Service reached 31.0%.' },
    { group: 'AI Platform / MLOps Infra (n=24 within n=155 analyzed JDs)', findings: 'K8s 87.5%, Observability 87.5%, AI Tooling/LLMOps/Agents 79.2%, Python 70.8%, GPU/vLLM/Inference 45.8%, FinOps 20.8%.' },
  ],
  mandatoryRule: 'Treat these percentages strictly as directional prioritization signals within the 2026-12-12 purposive snapshot. Refresh against 20-30 live postings when entering Gate R1/R2 job applications.',
};

export interface EffortBreakdownItem {
  module: string;
  studyHours: string;
  labsHours: string;
  projectHours: string;
  debugQuizHours: string;
  reviewAdrHours: string;
  totalBand: string;
}

export const EFFORT_HOURS_BREAKDOWN: EffortBreakdownItem[] = [
  { module: 'M1 Remaining (Track A+B)', studyHours: '1-2h', labsHours: '1-2h', projectHours: '1-2h', debugQuizHours: '1h', reviewAdrHours: '2-3h', totalBand: '6-10h' },
  { module: 'M2 Remaining (Track A+B)', studyHours: '10-14h', labsHours: '14-22h', projectHours: '10-15h', debugQuizHours: '4-6h', reviewAdrHours: '6-8h', totalBand: '44-65h' },
  { module: 'M3 (+ HiveBox Phase 3)', studyHours: '8-12h', labsHours: '12-16h', projectHours: '12-18h', debugQuizHours: '5-8h', reviewAdrHours: '5-8h', totalBand: '42-62h' },
  { module: 'M4 (+ HiveBox Phase 4)', studyHours: '14-20h', labsHours: '20-28h', projectHours: '16-24h', debugQuizHours: '8-12h', reviewAdrHours: '7-10h', totalBand: '65-94h' },
  { module: 'M5 (+ HiveBox Phase 5)', studyHours: '14-20h', labsHours: '24-34h', projectHours: '20-30h', debugQuizHours: '8-12h', reviewAdrHours: '8-12h', totalBand: '74-108h' },
  { module: 'M6 (+ HiveBox Phase 6)', studyHours: '14-20h', labsHours: '22-30h', projectHours: '18-26h', debugQuizHours: '8-12h', reviewAdrHours: '7-10h', totalBand: '69-98h' },
  { module: 'M7 (Standalone Capstone)', studyHours: '6-10h', labsHours: '12-16h', projectHours: '24-38h', debugQuizHours: '8-12h', reviewAdrHours: '8-12h', totalBand: '58-88h' },
];

export type CompetencyTier =
  | 'Essential Practical'
  | 'Conceptual'
  | 'Advanced Awareness'
  | 'Post-Roadmap';

export interface PrerequisiteSequenceRule {
  rule: string;
  tier: CompetencyTier;
  learnFirst: string;
  thenUnlock: string;
  whyOrderMatters: string;
  mappedStages: string;
}

export const PREREQUISITE_SEQUENCE_RULES: PrerequisiteSequenceRule[] = [
  {
    rule: '1. Linux OS -> Containers -> Kubernetes',
    tier: 'Essential Practical',
    learnFirst: 'Processes, signals (SIGTERM), filesystems, namespaces/cgroups (M2 -> M4)',
    thenUnlock: 'Docker containers & Kubernetes multi-node Pod scheduling (M4)',
    whyOrderMatters: 'Every container and Kubernetes Pod is an isolated Linux process scheduled across nodes.',
    mappedStages: 'M2 (2.4-2.8) -> M4 (4.5)',
  },
  {
    rule: '2. APIs & Contracts -> Cloud CLI / Console / SDK',
    tier: 'Essential Practical',
    learnFirst: 'HTTP methods, AuthN/AuthZ, Idempotency, Rate Limits, OpenAPI (M2-M3)',
    thenUnlock: 'AWS/GCP/Azure Cloud APIs, IAM calls, CLIs, and Terraform providers (M4-M5)',
    whyOrderMatters: 'Cloud services are HTTP APIs underneath; Console, CLI, and SDKs are authenticated API clients.',
    mappedStages: 'M2 (ext-2-1) -> M3 (FastAPI) -> M4 (4.8)',
  },
  {
    rule: '3. HTTP Routing (Nginx) -> Load Balancing -> Ingress / Mesh',
    tier: 'Essential Practical',
    learnFirst: 'Nginx Reverse Proxy path/host routing over FastAPI, headers, TLS (M3->M4 bridge)',
    thenUnlock: 'L4/L7 Load Balancers, Ingress-Nginx, Gateway API & Istio concept (M4-M6)',
    whyOrderMatters: 'Understand how a single proxy routes traffic to a live backend before distributing cluster traffic.',
    mappedStages: 'M3 (FastAPI) -> M4 (Nginx bridge + 4.5) -> M6 (Istio)',
  },
  {
    rule: '4. System Design & Async Queues -> Cloud Architectures',
    tier: 'Conceptual',
    learnFirst: 'Statelessness, SPOFs, caching, sync REST vs async Queues/DLQs (M4 before 4.8)',
    thenUnlock: 'Cloud architectures, multi-AZ VPC design & Kubernetes scaling (M4-M6)',
    whyOrderMatters: 'Cloud services only help once you understand scalability, reliability, and latency trade-offs.',
    mappedStages: 'M4 (Pre-Cloud System Design) -> M5-M6 (6.4)',
  },
  {
    rule: '5. Manual Cloud Provisioning -> Terraform IaC & KMS',
    tier: 'Essential Practical',
    learnFirst: 'Manual VPC, CIDR/subnets, route tables, NAT, SG, compute & teardown (M4)',
    thenUnlock: 'Modular Terraform HCL, Remote State + Locking + KMS encryption + Ansible diff (M5)',
    whyOrderMatters: 'Manual setup exposes routing, IAM, and billing traps so HCL is understood rather than copied blindly.',
    mappedStages: 'M4 (ext-4-1) -> M5 (5.5 + KMS)',
  },
  {
    rule: '6. Core Compute, Storage & Net -> Serverless & Multi-Cloud',
    tier: 'Conceptual',
    learnFirst: 'VMs/containers, VPC networking, S3/block storage, SQL vs NoSQL (M2-M5)',
    thenUnlock: 'Serverless FaaS trade-offs (cold starts, ENIs, limits) & AWS/GCP/Azure parity (M5)',
    whyOrderMatters: 'Serverless still obeys VPC networking, IAM, and execution bounds underneath its abstraction.',
    mappedStages: 'M2-M4 Core -> M5 (ext-5-1)',
  },
  {
    rule: '7. CI/CD Pipelines -> GitOps (Argo CD)',
    tier: 'Essential Practical',
    learnFirst: 'Tests, linting, CI cache hygiene, gitleaks/Trivy, immutable OCI artifacts (M3-M5)',
    thenUnlock: 'Declarative Pull GitOps reconciliation, rollback & Kyverno policies (M6)',
    whyOrderMatters: 'GitOps delivers verified immutable artifacts; weak CI simply automates broken releases faster.',
    mappedStages: 'M3 (3.6-3.8) -> M6 (6.8)',
  },
  {
    rule: '8. Monitoring (Metrics/Logs/OTel/SLOs) -> AIOps',
    tier: 'Essential Practical',
    learnFirst: 'Prometheus Golden Signals, Loki logs + trace_id, OTel spans, SLO Error Budgets (M4-M6)',
    thenUnlock: 'Read-only MCP diagnostics & AIOps incident correlation with human sign-off (M6)',
    whyOrderMatters: 'AI assistants cannot troubleshoot blind systems; reliable signals and SLO bounds must exist first.',
    mappedStages: 'M4 (4.6) -> M5 (5.7) -> M6 (ext-6-1)',
  },
  {
    rule: '9. LLM Fundamentals -> RAG & AI Agents',
    tier: 'Conceptual',
    learnFirst: 'Tokens, context limits, hallucination/secrets hygiene (M2) + Coding Agents above CI (M3)',
    thenUnlock: 'RAG & Agentic architectures (M6 Conceptual -> Post-M7 Production Builds)',
    whyOrderMatters: 'Agents wrap LLMs, retrieval, tools, and deterministic guardrails; coding agents belong above CI gates.',
    mappedStages: 'M2 (ext-2-5) -> M3 (ext-3-1) -> M6 (ext-6-1) -> Post-M7',
  },
  {
    rule: '10. CI/CD & Telemetry -> MLOps & AI Infrastructure',
    tier: 'Post-Roadmap',
    learnFirst: 'Deterministic CI/CD + Containers + K8s + Monitoring (M3-M6) -> MLOps concept (M6)',
    thenUnlock: 'Production MLOps pipelines & GPU Infra vLLM/MIG/DCGM/RDMA after Gate R5 (Post-M7)',
    whyOrderMatters: 'MLOps extends CI/CD to data/models/drift, and GPU clusters amplify weak Linux/K8s/FinOps habits.',
    mappedStages: 'M3-M6 Core -> Gate R5 -> Post-M7 Stages A-D',
  },
];

export interface DomainAuditSpec {
  domain: string;
  tier: CompetencyTier;
  placement: string;
  prerequisites: string;
  learningObjective: string;
  practicalOrArtifact: string;
  assessmentCriterion: string;
}

export const ROADMAP_2027_GAP_MATRIX: DomainAuditSpec[] = [
  {
    domain: '1. Networking & HTTP Routing (Nginx -> Ingress)',
    tier: 'Essential Practical',
    placement: 'M2 (DNS/TCP-IP) -> M3/M4 Bridge (Nginx) -> M4 (CIDR/NAT/TLS/LB)',
    prerequisites: 'Linux CLI (M2) + FastAPI running locally (M3)',
    learningObjective: 'Calculate CIDR subnets, configure Nginx reverse-proxy path routing, and trace TLS/NAT/firewall hops.',
    practicalOrArtifact: 'Nginx proxy_pass over FastAPI + manual VPC route/NAT/TLS curl trace.',
    assessmentCriterion: 'End-to-end packet trace Client->Nginx/LB->Ingress->Pod + broken selector/route RCA.',
  },
  {
    domain: '2. API Engineering (AuthN/AuthZ, Idempotency, 429, OpenAPI)',
    tier: 'Essential Practical',
    placement: 'M2 (ext-2-1 client) -> M3 (ext-3-1 FastAPI + pytest)',
    prerequisites: 'Python requests/json (M2) + FastAPI basics (M3)',
    learningObjective: 'Distinguish AuthN vs AuthZ scopes, design idempotent updates, parse OpenAPI, and handle 429 rate limits.',
    practicalOrArtifact: 'HiveBox FastAPI OpenAPI schemas + pytest mocking 401/403, 429 Retry-After, and 5xx.',
    assessmentCriterion: 'Passing unit/mock tests proving safe retries and zero secret leakage in error payloads.',
  },
  {
    domain: '3. Linux Internals (Signals, Syscalls, Memory, cgroups, systemd)',
    tier: 'Essential Practical',
    placement: 'M2 (8 RCA + systemd/fs) -> M4 (SIGTERM + cgroups/OOM)',
    prerequisites: 'Linux CLI & RHEL VM access (M2)',
    learningObjective: 'Diagnose systemd/filesystem/inode faults, inspect syscalls conceptually (strace), and handle SIGTERM/OOM in pods.',
    practicalOrArtifact: '8 RHEL RCA playbooks + FastAPI/Container SIGTERM graceful-shutdown & tight memory OOM drill.',
    assessmentCriterion: 'Root-cause proof using journalctl, df -i, free -m, dmesg, and K8s probe/exit-code logs.',
  },
  {
    domain: '4. Cloud Networking & Security (VPC, Routing, IAM OIDC, KMS)',
    tier: 'Essential Practical',
    placement: 'M4 (Manual VPC/NAT/SG) -> M5 (Terraform + IAM OIDC + KMS)',
    prerequisites: 'Networking & CIDR/TLS (M4)',
    learningObjective: 'Provision least-privilege VPC/Subnets/NAT/IAM manually first, then enforce KMS encryption on remote state/S3.',
    practicalOrArtifact: 'Verified manual AWS teardown + Terraform S3 backend with KMS encryption & OIDC CI role.',
    assessmentCriterion: 'Trivy config clean + zero static AWS keys + verified post-destroy zero-bill audit.',
  },
  {
    domain: '5. CI/CD (Caching, Rollback, Strategies, Supply Chain)',
    tier: 'Essential Practical',
    placement: 'M3 (CI Caching + gitleaks/Trivy) -> M6 (Cosign + Argo CD Rollback/Canary)',
    prerequisites: 'Git PR workflow (M2) + FastAPI/Docker (M3)',
    learningObjective: 'Accelerate builds safely with dependency/layer caching, promote immutable OCI images, and execute declarative rollbacks.',
    practicalOrArtifact: 'GitHub Actions cached pipeline + gitleaks/Trivy fail drills + Argo CD rollback drill (plus Jenkinsfile awareness).',
    assessmentCriterion: 'Failing secret/CVE PRs blocked deterministically; live drift & rollback verified.',
  },
  {
    domain: '6. Databases & Message Queues (SQL/NoSQL & Async DLQs)',
    tier: 'Conceptual',
    placement: 'M3 (SQL PostgreSQL vs Valkey + DB mocks) -> M4 (Queues/DLQ) -> M5 (/readyz & Backup)',
    prerequisites: 'API endpoints (M3)',
    learningObjective: 'Choose Relational ACID vs Key-Value TTL stores and Sync REST vs Async Queues/DLQs before deploying stateful tiers.',
    practicalOrArtifact: 'DB-error pytest mock (M3) + queue/DLQ trade-off note (M4) + Valkey/S3 /readyz failure drill (M5).',
    assessmentCriterion: 'Integration test proves clean HTTP 503 degradation when cache/DB is unreachable.',
  },
  {
    domain: '7. Distributed Systems & System Design (Before Cloud -> Stateful)',
    tier: 'Conceptual',
    placement: 'M4 (Pre-Cloud System Design before 4.8) -> M5 (CAP, Replication, Partitioning, Backpressure)',
    prerequisites: 'API engineering & caching concepts (M3–M4)',
    learningObjective: 'Evaluate stateless scaling, SPOFs, consistency vs availability, replication lag, sharding, and backpressure.',
    practicalOrArtifact: 'Pre-cloud architecture sketch (M4) + failure-mode notes for HiveBox cache/store/multi-AZ (M5).',
    assessmentCriterion: 'ADRs explicitly justify single-region/stateless choices and failure domains without buzzwords.',
  },
  {
    domain: '8. SRE, Observability & OTel (SLIs/SLOs, Error Budgets, Tracing)',
    tier: 'Essential Practical',
    placement: 'M4 (Prom Golden Signals) -> M5 (Loki trace_id + OTel Concept) -> M6 (Error Budget + Incident + DR)',
    prerequisites: 'Running K8s API (M4)',
    learningObjective: 'Compute Error Budgets & burn alerts, run Incident Lifecycle + Blameless Postmortems, and distinguish trace_id vs OTel spans.',
    practicalOrArtifact: 'Prometheus SLO alert rules + Error Budget policy + Loki trace_id isolation + timed DR restore + Postmortem.',
    assessmentCriterion: 'Alert triggers on injected latency/5xx; measured RTO/RPO and root cause traced via correlation ID.',
  },
  {
    domain: '9. Platform, Multi-Cloud, AI Ops & Specializations',
    tier: 'Advanced Awareness',
    placement: 'M5 (Multi-Cloud/Serverless/Ansible) -> M6 (Istio/AIOps/MLOps/RAG concepts) -> M7 (Golden Path) -> Post-M7',
    prerequisites: 'Core M1–M6 gates + Gate R5 for Post-M7',
    learningObjective: 'Map AWS/GCP/Azure parity, build 1 lightweight Golden Path template in M7, and defer Backstage/Crossplane/vLLM to Post-M7.',
    practicalOrArtifact: 'AWS<->GCP<->Azure table (M5) + Golden Path CI/Kustomize starter (M7); GPU/RAG/IDP builds strictly Post-M7.',
    assessmentCriterion: 'Passes Gate R5 Capstone without tool sprawl while articulating Post-M7 specialization prerequisites.',
  },
];

export const FOUNDATIONAL_GAPS_MATRIX = [
  { foundation: 'HTTP, DNS, TCP/IP & APIs-Before-Cloud mental model', placement: 'Module 1 recap -> Module 2 Track B (`ext-2-1`)', depth: 'Conceptual & curl/dig/ss flow trace (keeps M2 lean)' },
  { foundation: 'Python 6 Libs + Safe Subprocess + Day-1 Secrets + 8 Linux/Net RCA', placement: 'Module 2 Track A + B (`ext-2-2..2-4`)', depth: 'Essential Practical on RHEL (venv/pip checked separately)' },
  { foundation: 'API AuthN/AuthZ, Idempotency, Rate Limits (429), OpenAPI & SQL/NoSQL Intro', placement: 'Module 3 Track B (`ext-3-1`) + HiveBox P3', depth: 'Essential Practical (FastAPI + pytest HTTP/DB mocking) + CI Caching' },
  { foundation: 'Nginx HTTP Routing -> Pre-Cloud System Design & Async Queues', placement: 'Module 3->4 Bridge & Module 4 (`ext-4-1`) before 4.8 Cloud', depth: 'Essential Practical Nginx->FastAPI + Conceptual System Design/DLQ' },
  { foundation: 'CIDR/Subnetting, Route Tables, NAT, TLS + Manual AWS Provisioning & Teardown', placement: 'Module 4 Track B (`ext-4-1`) strictly before Terraform (M5)', depth: 'Essential Practical manual VPC/VM/S3 lifecycle + K8s SIGTERM/cgroups' },
  { foundation: 'Terraform + KMS Encryption + Distributed Systems & Multi-Cloud/Serverless/Ansible', placement: 'Module 5 Track B (`ext-5-1`)', depth: 'Essential Practical KMS/State/Readyz + Conceptual CAP/Parity/Serverless' },
  { foundation: 'Loki trace_id + OpenTelemetry Concepts -> SLOs, Error Budgets, Incidents, DR', placement: 'Module 5 -> Module 6 (`ext-6-1`)', depth: 'Essential Practical SLOs/DR/Postmortem + Conceptual OTel/Istio/AIOps/MLOps/RAG' },
  { foundation: 'Lightweight Golden Path Template & Post-M7 Gate Boundary', placement: 'Module 7 Capstone (`ext-7-1` / Gate R5) -> Post-M7', depth: 'Essential Practical Golden Path starter; GPU/vLLM/Backstage Post-Roadmap' },
];

export const CAPABILITY_LEVELS: { level: CapabilityLevel; meaning: string; evidenceRequired: string }[] = [
  { level: 'Understand', meaning: 'Explain concept, trade-offs, and why it exists', evidenceRequired: 'Clear explanation in own words without memorizing scripts' },
  { level: 'Implement', meaning: 'Build and configure correctly', evidenceRequired: 'Independent script/manifest or reviewed PR with understanding' },
  { level: 'Operate', meaning: 'Run, inspect, and observe in realistic environment', evidenceRequired: 'Working service/container with logs, health checks, and clean outputs' },
  { level: 'Troubleshoot', meaning: 'Reproduce failure, inspect signals, and isolate root cause', evidenceRequired: 'Captured error/logs, RCA reasoning, and verified fix' },
  { level: 'Optimize', meaning: 'Improve reliability, security, speed, or cost via measurement', evidenceRequired: 'Before/after measurements and documented ADR trade-off' },
];

export const OUT_OF_SCOPE_FOR_FOUNDATION = [
  'GPU cluster scheduling, MIG, or CUDA / RDMA networking (Post-Gate R5 Specialization)',
  'Model training, fine-tuning, or vLLM / Triton serving (Post-Gate R5 Specialization)',
  'Heavy Internal Developer Portal servers (Backstage) or Crossplane control planes during Core M2-M5',
  'Building custom Kubernetes Operators in Go or maintaining multi-cluster meshes during Core',
  'Docker Compose as a Module 2 closure requirement (explicitly excluded by Official 2.8)',
  'Delaying initial DevOps job readiness until finishing AI Infrastructure specialization',
];


export type EngineeringDepthCode = 'L1' | 'L2' | 'L3' | 'L4' | 'L5' | 'L6';
export type SequencePlacementTag =
  | 'Learn Now'
  | 'Introduce Conceptually'
  | 'Learn After Core'
  | 'Specialize Later';

export interface EngineeringDepthScaleItem {
  code: EngineeringDepthCode;
  label: string;
  definition: string;
  proofBar: string;
  antiConfusionRule: string;
}

export const ENGINEERING_DEPTH_SCALE: EngineeringDepthScaleItem[] = [
  {
    code: 'L1',
    label: 'L1 Awareness',
    definition: 'Understand what a technology or problem is, why it exists, and when NOT to adopt it.',
    proofBar: 'Concise conceptual trade-off explanation without claiming implementation skill.',
    antiConfusionRule: 'Mentioning Backstage or eBPF in a JD never requires building one during Core M2-M5.',
  },
  {
    code: 'L2',
    label: 'L2 Working Knowledge',
    definition: 'Use documented flags, existing configs, and templates safely inside guided tasks.',
    proofBar: 'Valid CLI/config execution while explaining side effects and failure signals.',
    antiConfusionRule: 'Copying Helm charts or Terraform snippets does NOT prove Operational competence.',
  },
  {
    code: 'L3',
    label: 'L3 Hands-on',
    definition: 'Build, configure, automate, and test components independently from scratch.',
    proofBar: 'Reproducible PR/repo with automated pass + failure path tests (`pytest`, `Trivy`, `Plan`).',
    antiConfusionRule: 'Must work reproducibly outside personal laptop hacks.',
  },
  {
    code: 'L4',
    label: 'L4 Operational',
    definition: 'Run, inspect telemetry, inject faults, and troubleshoot under realistic failure conditions.',
    proofBar: 'Reproduce outage -> isolate root cause from logs/metrics/events -> verify fix + RCA.',
    antiConfusionRule: 'Minimum bar for employability (`Gate R0-R2`) across Linux, Networking, APIs & K8s.',
  },
  {
    code: 'L5',
    label: 'L5 Advanced',
    definition: 'Optimize latency/cost/throughput, harden supply-chain security, and scale multi-workload platforms.',
    proofBar: 'Quantified before/after latency/cost benchmarks + signed artifacts + policy/DR drills.',
    antiConfusionRule: 'Target bar closing Core (`M6-M7`) and entering Senior Platform / SRE roles.',
  },
  {
    code: 'L6',
    label: 'L6 Architecture',
    definition: 'Design multi-system infrastructure under reliability, security, and financial constraints; justify trade-offs.',
    proofBar: 'Written ADRs/RFCs, threat models, blast-radius isolation, and unit-economics models.',
    antiConfusionRule: 'Top 1% Staff / Principal / AI Infrastructure Architect standard.',
  },
];

export interface TopTierCompetencyItem {
  id: number;
  area: string;
  placementTag: SequencePlacementTag;
  whyItMatters: string;
  whenToLearn: string;
  prerequisites: string;
  expectedDepth: string;
  practicalEvidence: string;
  careerRelevance: string;
}

export const TOP_TIER_COMPETENCY_MAP: TopTierCompetencyItem[] = [
  {
    id: 1,
    area: '1. Linux Internals & Systems Engineering',
    placementTag: 'Learn Now',
    whyItMatters: 'Every container, Kubernetes node, and GPU host runs Linux; 90%+ of real outages show up as OS, disk, process, signal, or cgroup failures.',
    whenToLearn: 'Core L4 in M2 -> deeper cgroups/perf/eBPF awareness in M6 and L5 Post-M7.',
    prerequisites: 'Terminal & RHEL administration (`M2` 2.4-2.6).',
    expectedDepth: 'L4 Operational (Core M2-M6) -> L5-L6 Advanced Internals (Post-M7).',
    practicalEvidence: '8 solved OS/Network RCA drills + k6/perf saturation & cgroup throttling diagnostic note.',
    careerRelevance: 'Essential across Junior Linux/Cloud Ops through Staff AI Kernel/Host tuning.',
  },
  {
    id: 2,
    area: '2. Networking & Distributed Systems',
    placementTag: 'Learn Now',
    whyItMatters: 'Bridges OS CLI to cloud VPCs, Kubernetes Ingress/DNS, TLS failures, retries/backpressure, and multi-region failover.',
    whenToLearn: 'HTTP/DNS in M2 -> Cloud/K8s Networking Bridge in M4 -> Distributed failure modes in M5-M7 -> RDMA Post-M7.',
    prerequisites: 'Linux sockets (`ss/dig`), HTTP/REST fundamentals.',
    expectedDepth: 'L4 Operational (`M2-M4`) -> L5-L6 Multi-Region/Distributed (`M6-Post-M7`).',
    practicalEvidence: 'Client->DNS->TLS->Ingress->Service->Pod trace + Valkey dependency failure/recovery simulation.',
    careerRelevance: 'Top blocker separating real SRE/Platform engineers from script copiers (75% in SRE JDs).',
  },
  {
    id: 3,
    area: '3. Cloud & Infrastructure Architecture',
    placementTag: 'Learn Now',
    whyItMatters: 'Standardizes reproducible VPC, IAM, remote state, multi-environment promotion, and blast-radius isolation.',
    whenToLearn: 'Cost checklist M4 -> Terraform/AWS VPC & IAM in M5 -> Multi-env & Capstone M6-M7.',
    prerequisites: 'Networking Bridge (`M4`) + Git/CI gates (`M3`).',
    expectedDepth: 'L4-L5 Advanced (`M5-M7`) -> L6 Landing Zones & Self-Service (`Post-M7`).',
    practicalEvidence: 'Modular Terraform Plan-in-PR + AWS S3 remote state + verified Cost-Aware teardown + ADRs #4-#5.',
    careerRelevance: 'Core hiring signal in 76%-84% of Platform & DevOps postings.',
  },
  {
    id: 4,
    area: '4. Advanced Kubernetes & Platform Engineering',
    placementTag: 'Introduce Conceptually',
    whyItMatters: 'Elevates single-app deployments into governed multi-tenant Golden Paths without drowning in premature Backstage/Crossplane bloat.',
    whenToLearn: 'Core Kind/Probes/Ingress M4 -> Helm/Kustomize M5 -> Argo CD/Kyverno/Multi-Tenancy M6 -> IDP/Crossplane after M7.',
    prerequisites: 'Docker (`M3`), Cloud Networking (`M4`), Terraform (`M5`).',
    expectedDepth: 'L4 Operational (`M4-M5`) -> L5 Platform Guardrails (`M6-M7`) -> L6 IDP/Operators (`Post-M7`).',
    practicalEvidence: '3 Kind failure RCAs (`M4`) + Argo CD drift recovery & Kyverno policy rejection (`M6`) + M7 Golden Path repo.',
    careerRelevance: 'Platform Staff+ JDs show 70.3% K8s + 23.4% IDP/Crossplane vs ~2% at entry DevOps.',
  },
  {
    id: 5,
    area: '5. SRE, Observability, SLOs & Incident Mgmt',
    placementTag: 'Learn Now',
    whyItMatters: 'Top #1 SRE competency (94.2% in sample); turns reactive alerting into measurable error budgets, fast RCA, and proven recovery.',
    whenToLearn: 'Golden Signals M4 -> Loki+trace_id M5 -> SLIs/SLOs/Error Budgets/DR/Postmortems M6 -> OTel depth Post-M7.',
    prerequisites: 'API endpoints (`M3`), containerized service (`M4`).',
    expectedDepth: 'L4 (`M4-M5`) -> L5 SRE Operations (`M6-M7`) -> L6 Distributed OTel (`Post-M7`).',
    practicalEvidence: 'Live Grafana freshness/latency panel + timed Backup/Restore DR drill + Blameless Postmortem.',
    careerRelevance: 'Separates resilient SREs (`Canonical/Grafana/Procore` tier) from firefighting ops.',
  },
  {
    id: 6,
    area: '6. Security Engineering & Supply Chain Security',
    placementTag: 'Learn Now',
    whyItMatters: 'Highest cross-market signal (84%-90% DevOps/Platform; 57.8% Staff+); secures secrets, images, IaC, and AI-assisted PRs deterministically.',
    whenToLearn: 'Day-1 secrets/permissions M2 -> gitleaks + Trivy M3-M4 -> Cosign + SBOM + Kyverno + Threat Model M6-M7.',
    prerequisites: 'Git hygiene (`M2`), CI pipelines (`M3`).',
    expectedDepth: 'L4 Operational (`M3-M4`) -> L5 Supply Chain (`M6-M7`) -> L6 Zero-Trust (`Post-M7`).',
    practicalEvidence: 'Deliberate leak caught by gitleaks, CRITICAL CVE caught by Trivy, privileged pod blocked by Kyverno, signed OCI artifacts.',
    careerRelevance: 'Mandatory gate across enterprise Cairo, Gulf, EMEA, and global Platform teams.',
  },
  {
    id: 7,
    area: '7. Python & Go for Infrastructure Engineering',
    placementTag: 'Learn After Core',
    whyItMatters: 'Python (`56-70%`) powers automation & AI control planes; Go (`51.6%` Staff+ / `50%` SRE) builds real K8s controllers, CLIs, and exporters.',
    whenToLearn: 'Python `L3-L4` in M2-M3; Go **introduced conceptually M6** and built **Hands-on Post-M7** so Go never blocks first-job speed.',
    prerequisites: 'Python libraries/APIs (`M2-M3`) + K8s API/controllers understanding (`M6-M7`).',
    expectedDepth: 'Python L4 (`M2-M5`) -> L5 (`Post-M7`); Go L1-L2 (`M6`) -> L4-L5 (`Post-M7`).',
    practicalEvidence: 'Tested Python Inspector & FastAPI service (`M2-M3`) + Post-M7 Go CLI/Prometheus exporter or minimal controller.',
    careerRelevance: 'The decisive technical barrier separating Top 1% Staff builders from YAML-only DevOps.',
  },
  {
    id: 8,
    area: '8. Performance Engineering & Cost Optimization',
    placementTag: 'Learn Now',
    whyItMatters: 'Links architecture to latency SLAs (`p95/p99`) and cloud/GPU unit economics (`$/req`, `$/1M tokens`) without runaway cloud bills.',
    whenToLearn: 'Cost-Aware Checklist M4 -> Terraform FinOps M5 -> k6 saturation + K8s limits M6 -> Token/GPU FinOps Post-M7.',
    prerequisites: 'Metrics/monitoring (`M4`) + Cloud/K8s provisioning (`M5`).',
    expectedDepth: 'L3-L4 Cost Hygiene (`M4-M5`) -> L5 Performance & Right-Sizing (`M6-M7`) -> L6 Unit Economics (`Post-M7`).',
    practicalEvidence: 'AWS Budget Alert + clean teardown log (`M4-M5`) + k6 before/after bottleneck fix + Monthly FinOps Sheet (`M6-M7`).',
    careerRelevance: 'Appears in 25.0% of AI Infra elite postings & critical for Cloud Architect credibility.',
  },
  {
    id: 9,
    area: '9. AI/ML Infra, GPU Workloads & Model Serving',
    placementTag: 'Specialize Later',
    whyItMatters: 'Top-tier specialization (`vLLM`, `Triton`, `MIG/DCGM`, `LiteLLM` routing, `RDMA`) built squarely atop solid Linux, K8s, Networking, and FinOps.',
    whenToLearn: 'Safe AI SDLC review (`M1-M4`) + Read-only MCP (`M6`) -> **Formal Stages A-D ONLY after Gate R5 / Module 7 Capstone**.',
    prerequisites: 'Completed Core (`M1-M7`) + Capstone (`Gate R5`) + solid Python/Go & K8s Telemetry.',
    expectedDepth: 'L1-L2 Bounded AI Use (`Core`) -> L5-L6 AI Infrastructure Specialization (`Post-M7`).',
    practicalEvidence: 'Post-M7 served LLM benchmark (TTFT, throughput, VRAM/DCGM dashboard, LiteLLM cost/latency routing & failover).',
    careerRelevance: 'Directly aligns with Cairo/Dubai/Global AI Platform Engineer -> AI Infrastructure Architect track.',
  },
];

export interface CareerDifferentiationItem {
  tier: string;
  depthRange: string;
  coreIdentity: string;
  mandatoryProofArtifacts: string[];
  whatSeparatesFromBelow: string;
}

export const CAREER_DIFFERENTIATION_MATRIX: CareerDifferentiationItem[] = [
  {
    tier: '1. Average Engineer',
    depthRange: 'L1 – L2',
    coreIdentity: 'Follows tutorials and AI prompts; treats tools as disconnected checklists.',
    mandatoryProofArtifacts: ['Course completion notes without automated tests or failure handling'],
    whatSeparatesFromBelow: 'Entry awareness only; fails when DNS breaks, pods loop, or AI output hides a bug.',
  },
  {
    tier: '2. Strong Engineer (Gate R0–R2 Target)',
    depthRange: 'L3 – L4',
    coreIdentity: 'Builds clean APIs, containers, and K8s deployments; diagnoses Linux/Net/K8s failures independently.',
    mandatoryProofArtifacts: ['Python System Inspector', 'HiveBox Phase 3-4 CI/Telemetry', '8 OS/Net + 3 K8s RCAs', 'ADRs #1-#3'],
    whatSeparatesFromBelow: 'Proves Execute + Explain + Troubleshoot under injected failures rather than passive video checklists.',
  },
  {
    tier: '3. Senior Engineer (Gate R4–R5 Target)',
    depthRange: 'L4 – L5',
    coreIdentity: 'Owns IaC modules, pull GitOps, supply-chain security, SLOs, DR drills, and FinOps end-to-end.',
    mandatoryProofArtifacts: ['Standalone Module 7 Capstone Repo', 'Cosign + Kyverno admission proofs', 'Timed DR Restore + Blameless Postmortem', 'FinOps Sheet'],
    whatSeparatesFromBelow: 'Enforces deterministic guardrails, recovers real state drift/data loss within RTO/RPO, and quantifies cost.',
  },
  {
    tier: '4. Staff / Principal Engineer (Market B Top 1%)',
    depthRange: 'L5 – L6',
    coreIdentity: 'Multi-team multiplier: builds Golden Path abstractions in Go/Python, masters Linux/K8s internals & systemic reliability.',
    mandatoryProofArtifacts: ['Custom Go CLI/K8s Controller or Exporter', 'k6/eBPF tail-latency profiling case study', 'Cross-team Architecture RFCs', 'Zero-trust org standards'],
    whatSeparatesFromBelow: '51.6% of Staff+ roles require Go/Rust/C++ + 46.9% explicit Architecture trade-offs beyond YAML operations.',
  },
  {
    tier: '5. Top-Tier Architect (Platform / AI Infra)',
    depthRange: 'L6 Architecture',
    coreIdentity: 'Designs multi-region platforms and GPU/LLM inference clusters balancing latency, reliability, security, and token/cloud unit economics.',
    mandatoryProofArtifacts: ['Production-grade AI Serving Platform (`vLLM` + `LiteLLM` + `DCGM` + `MIG`)', 'Threat Model & Failover Matrix', 'Cost/1M-Tokens Capacity Model'],
    whatSeparatesFromBelow: 'Architects complete distributed compute + inference systems grounded in hard physics, OS/network limits, and financial ROI.',
  },
];

export interface MarketMobilityTrackItem {
  market: string;
  observed60dCount: string;
  roleSplit: string;
  visaAndArrangement: string;
  flightAndFrequentVisitReality: string;
  compensationAndNetNotes: string;
  strategicVerdict: string;
}

export const THREE_MARKET_MOBILITY_MATRIX: MarketMobilityTrackItem[] = [
  {
    market: 'Market 1: Egypt-Based (Local / Hybrid / Remote-in-Egypt)',
    observed60dCount: '50 Verified Eligible (out of 50)',
    roleSplit: 'Platform: 9 · SRE: 8 · DevOps: 33',
    visaAndArrangement: 'Zero visa friction; Cairo/Alexandria hybrid or 100% Remote-Egypt (`Powerprozesse`, `FullStack`, `Canonical`, `Henkel`, `SDG Group`, `Thndr`).',
    flightAndFrequentVisitReality: 'Maximum family proximity (same timezone UTC+2; domestic travel only).',
    compensationAndNetNotes: 'Salaries Not Listed in 50/50 scraped postings; lowest living baseline allowing rapid technical savings/runway while passing R0-R5.',
    strategicVerdict: 'Eligible — Primary launchpad for Gates R0-R2 without relocation delays.',
  },
  {
    market: 'Market 2: Global Remote (Work from Egypt Worldwide)',
    observed60dCount: '1 Eligible + 1 EMEA w/ cond. (38 Unverified · 6 Ineligible)',
    roleSplit: 'Total 46 -> Platform: 10 · SRE: 20 · DevOps: 16',
    visaAndArrangement: 'Global EOR (`Remote.com/Deel`) or B2B contractor (`Jibble Group Worldwide HQ` Eligible; `Abnormal EMEA` EOR check). No relocation required.',
    flightAndFrequentVisitReality: 'Ideal for family proximity (live in Egypt year-round while earning cross-border income; optional occasional travel).',
    compensationAndNetNotes: 'World remote benchmarks (`USD` / `GBP` / `EUR`) offer top purchasing-power arbitrage in Egypt; verify exact net contractor tax compliance.',
    strategicVerdict: 'Eligible / Conditions — Highest ROI once Platform/SRE seniority (`Gate R4-R5+`) is proven.',
  },
  {
    market: 'Market 3A: Relocation — Gulf (UAE / KSA / GCC)',
    observed60dCount: '14 Eligible w/ cond. · 1 Unverified (out of 15)',
    roleSplit: 'High DevOps / Cloud / AI Platform enterprise & consultancy demand (`DICETEK`, `Tungsten`, `Devsinc`, `Codvo.ai`)',
    visaAndArrangement: 'On-site/Hybrid; employer-sponsored resident work visas are standard market practice, though silent in scraped JDs (confirm package explicitly).',
    flightAndFrequentVisitReality: 'Best International Frequent-Visit Score: ~2.5–3.5h direct high-frequency flights to Cairo/Alexandria — monthly or long-weekend visits practical.',
    compensationAndNetNotes: '0% personal income tax; salaries Not Listed in scraped JDs (validate housing cost vs net savings + annual flight allowance).',
    strategicVerdict: 'Eligible with conditions — Strongest physical relocation balance for frequent Egypt family visits.',
  },
  {
    market: 'Market 3B: Relocation — Europe & UK',
    observed60dCount: '37 Eligible w/ cond. · 4 Ineligible · 3 Unverified (out of 44)',
    roleSplit: 'Strong SRE & Platform depth (`Grafana Labs`, `GitLab`, `Dataiku`, `Ledgy`)',
    visaAndArrangement: 'Requires Skilled Worker / EU Blue Card visa sponsorship confirmation + confirming hybrid work-from-abroad days.',
    flightAndFrequentVisitReality: 'Moderate Frequent-Visit Score: ~3.5–5.5h direct flights to Egypt; practical every 1–2 months IF hybrid/remote-abroad days allow.',
    compensationAndNetNotes: 'Disclosed sample gross bands: UK DevOps `GBP 60k–75k/yr`, UK Sr SRE `GBP 94.5k–113.4k/yr`, DE DevOps `EUR 40k–97k/yr` (before ~30–45% tax/rent estimates).',
    strategicVerdict: 'Eligible with conditions — Strong career growth; negotiate explicit visa & annual remote-from-Egypt allowance.',
  },
  {
    market: 'Market 3C: Relocation — North America & East Asia (US / CA / APAC)',
    observed60dCount: '66 Eligible w/ cond. · 8 Ineligible · 13+ Unverified',
    roleSplit: 'Dominated by Senior/Staff/Principal SRE, Platform & AI Infra',
    visaAndArrangement: 'Strict visa barriers (`H-1B/L-1/O-1`); clearance/US-Person roles (`8+`) explicitly Ineligible.',
    flightAndFrequentVisitReality: 'Low Frequent-Visit Feasibility: ~11–14h+ long-haul flights, expensive tickets & jet lag make monthly/bi-monthly Egypt trips impractical.',
    compensationAndNetNotes: 'Highest gross bands (`USD 115k–314k/yr`, e.g. `GitLab`, `Google`, `Ethos`), offset by high local taxes/housing/flights.',
    strategicVerdict: 'Eligible with conditions — Prioritize Market 2 Global Remote roles with these orgs before physical relocation.',
  },
];

export interface AiInfraStageItem {
  stage: string;
  title: string;
  prerequisites: string;
  coreTechnologies: string[];
  engineeringFocus: string;
  measurableArtifact: string;
}

export const AI_INFRA_SPECIALIZATION_STAGES: AiInfraStageItem[] = [
  {
    stage: 'Stage A',
    title: 'GPU Systems, Linux Kernel & Driver Foundations',
    prerequisites: 'Passed Gate R5 (M7 Capstone) + L4-L5 Linux (`cgroups`, containers, systemd)',
    coreTechnologies: ['NVIDIA Drivers & CUDA Toolkit', 'NVIDIA Container Toolkit', 'Kubernetes GPU Operator', 'nvidia-smi & Device Plugins'],
    engineeringFocus: 'Understand host-to-container GPU passthrough, VRAM sizing, PCIe vs NVLink topology, and thermal/OOM failure modes.',
    measurableArtifact: 'Reproducible GPU container runtime diagnostic lab + node driver/runtime failure recovery playbook.',
  },
  {
    stage: 'Stage B',
    title: 'Production Model Serving & Inference Engines',
    prerequisites: 'Stage A + L4 Python/FastAPI + Prometheus telemetry (`M4-M5`)',
    coreTechnologies: ['vLLM', 'Triton Inference Server', 'PagedAttention / KV-Cache', 'Continuous Batching & Quantization'],
    engineeringFocus: 'Optimize Time-To-First-Token (TTFT), Inter-Token Latency (TPOT), throughput (`tokens/sec`), and graceful queue backpressure.',
    measurableArtifact: 'Live benchmark comparing batching/quantization profiles with latency histograms (`p50/p95/p99`) & load-shedding tests.',
  },
  {
    stage: 'Stage C',
    title: 'GPU Scheduling, Multi-Tenancy, DCGM & High-Perf Networking',
    prerequisites: 'Stage B + L5 Kubernetes & Networking (`M4-M6`)',
    coreTechnologies: ['MIG (Multi-Instance GPU)', 'Dynamic Resource Allocation (DRA)', 'NVIDIA DCGM Exporter + Grafana', 'RDMA / RoCEv2 / InfiniBand Concepts'],
    engineeringFocus: 'Prevent idle GPU waste via MIG partitioning, track SM occupancy & ECC memory errors in DCGM, and diagnose tail-latency jitter.',
    measurableArtifact: 'Kubernetes multi-model GPU allocation demo with live DCGM Grafana alerts + MIG contention troubleshooting report.',
  },
  {
    stage: 'Stage D',
    title: 'Enterprise AI Gateways, Token FinOps & Security Architecture',
    prerequisites: 'Stages A-C + Security/Supply Chain (`M6`) + ADRs',
    coreTechnologies: ['LiteLLM / AI Gateway Routing', 'Cost per 1M Tokens FinOps', 'Fallback & Multi-Provider Routing', 'Data Sensitivity & Prompt/Tool Sandboxing'],
    engineeringFocus: 'Route workloads across self-hosted open models and external APIs driven by latency SLA, cost/1M tokens, PII boundaries, and circuit-breakers.',
    measurableArtifact: 'Full AI Platform Capstone Extension (`vLLM` + `LiteLLM` + `DCGM` + `Cost/1M-token dashboard` + Security Threat Model & ADRs).',
  },
];

export interface CloudSecFinOpsItem {
  pillar: 'Cloud Security' | 'Supply Chain' | 'Kubernetes Guardrails' | 'FinOps & Cost Control';
  stageIntroduced: string;
  controlsAndTools: string;
  failureOrAbusePrevented: string;
  verificationGate: string;
}

export const CLOUD_SECURITY_FINOPS_MATRIX: CloudSecFinOpsItem[] = [
  {
    pillar: 'Cloud Security',
    stageIntroduced: 'M4 Networking -> M5 AWS IAM/VPC',
    controlsAndTools: 'Least-privilege IAM roles, OIDC federated CI auth (zero long-lived AWS keys in GitHub), private subnets, explicit SG/NACL rules.',
    failureOrAbusePrevented: 'Credential exfiltration, wide `0.0.0.0/0` admin exposure, lateral blast radius across cloud accounts.',
    verificationGate: '`Trivy config` + IAM policy dry-run + 0 static AWS keys.',
  },
  {
    pillar: 'Supply Chain',
    stageIntroduced: 'M3 CI -> M6 Release',
    controlsAndTools: 'Separated `gitleaks` (git history) + `Trivy fs/image` (CVEs) + `SBOM` + keyless `Cosign` OCI signatures + `Dependabot` + pinned SHAs.',
    failureOrAbusePrevented: 'Committed API keys, vulnerable base images, tampered container tags, mutable action hijacking.',
    verificationGate: 'Failing secret/CVE test PRs blocked; signed images verified cleanly pre-deploy.',
  },
  {
    pillar: 'Kubernetes Guardrails',
    stageIntroduced: 'M4 Probes/Limits -> M6 Kyverno',
    controlsAndTools: '`non-root` containers, read-only rootfs, dropped capabilities, `ResourceQuota`, `LimitRange`, `NetworkPolicy` default-deny, `Kyverno` policies.',
    failureOrAbusePrevented: 'Privileged container escapes, noisy-neighbor OOM storms, unrestricted cross-namespace sniffing.',
    verificationGate: 'Kyverno rejects privileged test Pod; NetworkPolicy blocks unauthorized cross-ns curl.',
  },
  {
    pillar: 'FinOps & Cost Control',
    stageIntroduced: 'M4 Checklist -> M5 Terraform -> M6 K8s -> Post-M7 GPU',
    controlsAndTools: 'Pre-lab resource inventory, AWS Budget Alerts (`$1/$5/$10`), verified `terraform destroy`, K8s `requests/limits` right-sizing, Spot/GPU utilization.',
    failureOrAbusePrevented: 'Silent orphan NAT Gateways (`~$32/mo` each), idle Load Balancers, over-provisioned K8s/GPU nodes.',
    verificationGate: 'Filled Cost-Aware Checklist + Budget Alert proof + before/after monthly cost & CPU/RAM optimization sheet.',
  },
];

export interface SprintClosureItem {
  phase: 'P0' | 'P1-A' | 'P1-B' | 'P2';
  deliverable: string;
  websiteStatus: 'Completed';
  learnerStatusNote: string;
  evidenceAnchor: string;
}

export const SPRINT_CLOSURE_INVENTORY: SprintClosureItem[] = [
  {
    phase: 'P0',
    deliverable: '5-Dimension Progress Ledger, Baseline Separation, M1 AI Gate & M2 Operational Foundations',
    websiteStatus: 'Completed',
    learnerStatusNote: 'M1 Needs Review · M2 In Progress · HiveBox P1 Needs Review / P2 Completed (CLI)',
    evidenceAnchor: '/sre-dev + /foundations/module-01..02',
  },
  {
    phase: 'P1-A',
    deliverable: 'Modules 3–4 Extensions, HiveBox P1–P4 Specs, Career Evidence Gates (R0–R5) & Market Archive',
    websiteStatus: 'Completed',
    learnerStatusNote: 'M3-M4 Not Started (locked behind Gate R0 closure)',
    evidenceAnchor: '/foundations/module-03..04 + /sre-dev/career-readiness',
  },
  {
    phase: 'P1-B',
    deliverable: 'Modules 5–7 Extensions, HiveBox P5–P7 Blueprint, M7 Standalone Capstone, 6-Depth L1-L6, 9-Area Competency Map & 3-Market Mobility',
    websiteStatus: 'Completed',
    learnerStatusNote: 'M5-M7 Not Started (locked sequentially after M4 / Gate R2)',
    evidenceAnchor: '/foundations/module-05..07 + /projects/hivebox + /sre-dev/platform-and-sre',
  },
  {
    phase: 'P2',
    deliverable: 'Post-M7 AI Infrastructure Track (Stages A–D), Cloud Security & FinOps Matrix & Final Sprint Verification',
    websiteStatus: 'Completed',
    learnerStatusNote: 'Post-M7 Deferred — unlocks ONLY after passing Gate R5 (Module 7 Capstone)',
    evidenceAnchor: '/sre-dev/ai-infrastructure + /sre-dev/cloud-security-finops',
  },
];

// ==================== Locale-Aware Helpers (EN / AR) ====================

export function isArabicLocale(locale?: string): boolean {
  return locale === 'ar';
}

export function getGoverningStandard(locale?: string): string {
  return isArabicLocale(locale) ? GOVERNING_STANDARD_AR : GOVERNING_STANDARD;
}

export function getCareerSequenceDirective(locale?: string): string {
  return isArabicLocale(locale) ? CAREER_SEQUENCE_DIRECTIVE_AR : CAREER_SEQUENCE_DIRECTIVE;
}

export function getStatusLabel(status: ProgressStatus, locale?: string): string {
  return isArabicLocale(locale) ? STATUS_LABELS_AR[status] ?? status : status;
}

export function getSourceLabel(type: SourceType, locale?: string): string {
  if (isArabicLocale(locale)) return SOURCE_LABELS_AR[type];
  const en: Record<SourceType, string> = {
    original: 'Original Roadmap',
    extension: 'SRE Dev Extension',
    future: 'Future Specialization',
  };
  return en[type];
}

export function getDepthLabel(depth: LearningDepth, locale?: string): { short: string; full: string } {
  if (isArabicLocale(locale)) return DEPTH_LABELS_AR[depth];
  const en: Record<LearningDepth, { short: string; full: string }> = {
    'Hands-on': { short: depth, full: 'Hands-on (Required Proof)' },
    Understand: { short: depth, full: 'Understand (Concept)' },
    Awareness: { short: depth, full: 'Awareness Only' },
    Deferred: { short: depth, full: 'Deferred (Post-Core)' },
  };
  return en[depth];
}

export function getTrackLabel(track: RoadmapTrack | 'Post-Core Specialization', locale?: string): string {
  return isArabicLocale(locale) ? TRACK_LABELS_AR[track] ?? track : track;
}

export function getCapabilityLabel(level: CapabilityLevel, locale?: string): string {
  return isArabicLocale(locale) ? CAPABILITY_LABELS_AR[level] ?? level : level;
}

export function getPlacementTagLabel(tag: SequencePlacementTag, locale?: string): string {
  return isArabicLocale(locale) ? PLACEMENT_TAG_LABELS_AR[tag] ?? tag : tag;
}

export function getCompetencyTierLabel(tier: CompetencyTier, locale?: string): string {
  return isArabicLocale(locale) ? COMPETENCY_TIER_LABELS_AR[tier] ?? tier : tier;
}

export function getDomainLabel(domain: SkillDistributionItem['domain'], locale?: string): string {
  return isArabicLocale(locale) ? DOMAIN_LABELS_AR[domain] ?? domain : domain;
}

export function getClassificationLabel(
  classification: Module2TopicItem['classification'],
  locale?: string,
): string {
  return isArabicLocale(locale)
    ? CLASSIFICATION_LABELS_AR[classification] ?? classification
    : classification;
}

export function getExperienceScopeLabel(scope: string, locale?: string): string {
  return isArabicLocale(locale) ? EXPERIENCE_SCOPE_LABELS_AR[scope] ?? scope : scope;
}

export function getFiveDimensionProgressModel(locale?: string): DimensionStatusItem[] {
  return isArabicLocale(locale) ? FIVE_DIMENSION_PROGRESS_MODEL_AR : FIVE_DIMENSION_PROGRESS_MODEL;
}

export function getCoreModuleProgress(locale?: string): ModuleProgressItem[] {
  if (!isArabicLocale(locale)) return CORE_MODULE_PROGRESS;
  return CORE_MODULE_PROGRESS.map((mod) => ({
    ...mod,
    ...(CORE_MODULE_OVERRIDES_AR[mod.id] ?? {}),
  }));
}

export function getModule2DetailedStatus(locale?: string): Module2TopicItem[] {
  if (!isArabicLocale(locale)) return MODULE_2_DETAILED_STATUS;
  return MODULE_2_DETAILED_STATUS.map((item, idx) => ({
    ...item,
    ...(MODULE_2_TOPIC_OVERRIDES_AR[idx] ?? {}),
  }));
}

export function getModule2ClosureSequence(locale?: string): string[] {
  return isArabicLocale(locale) ? MODULE_2_CLOSURE_SEQUENCE_AR : MODULE_2_CLOSURE_SEQUENCE;
}

export function getHiveboxPhasesBaseline(locale?: string) {
  if (!isArabicLocale(locale)) return HIVEBOX_PHASES_BASELINE;
  return HIVEBOX_PHASES_BASELINE.map((p, idx) => ({
    ...p,
    ...(HIVEBOX_PHASES_OVERRIDES_AR[idx] ?? {}),
  }));
}

export function getHiveboxEngineeringSpecs(locale?: string): HiveBoxPhaseSpec[] {
  if (!isArabicLocale(locale)) return HIVEBOX_ENGINEERING_SPECS;
  return HIVEBOX_ENGINEERING_SPECS.map((spec, idx) => ({
    ...spec,
    ...(HIVEBOX_SPECS_OVERRIDES_AR[idx] ?? {}),
  }));
}

export function getEvidenceGatesCareer(locale?: string): EvidenceGateItem[] {
  return isArabicLocale(locale) ? EVIDENCE_GATES_CAREER_AR : EVIDENCE_GATES_CAREER;
}

export function getEffortHoursBreakdown(locale?: string): EffortBreakdownItem[] {
  return isArabicLocale(locale) ? EFFORT_HOURS_BREAKDOWN_AR : EFFORT_HOURS_BREAKDOWN;
}

export function getSkillDistributionCatalog(locale?: string): SkillDistributionItem[] {
  return isArabicLocale(locale) ? SKILL_DISTRIBUTION_CATALOG_AR : SKILL_DISTRIBUTION_CATALOG;
}

export function getEngineeringDepthScale(locale?: string): EngineeringDepthScaleItem[] {
  return isArabicLocale(locale) ? ENGINEERING_DEPTH_SCALE_AR : ENGINEERING_DEPTH_SCALE;
}

export function getTopTierCompetencyMap(locale?: string): TopTierCompetencyItem[] {
  return isArabicLocale(locale) ? TOP_TIER_COMPETENCY_MAP_AR : TOP_TIER_COMPETENCY_MAP;
}

export function getCareerDifferentiationMatrix(locale?: string): CareerDifferentiationItem[] {
  return isArabicLocale(locale) ? CAREER_DIFFERENTIATION_MATRIX_AR : CAREER_DIFFERENTIATION_MATRIX;
}

export function getThreeMarketMobilityMatrix(locale?: string): MarketMobilityTrackItem[] {
  return isArabicLocale(locale) ? THREE_MARKET_MOBILITY_MATRIX_AR : THREE_MARKET_MOBILITY_MATRIX;
}

export function getAiInfraSpecializationStages(locale?: string): AiInfraStageItem[] {
  return isArabicLocale(locale) ? AI_INFRA_SPECIALIZATION_STAGES_AR : AI_INFRA_SPECIALIZATION_STAGES;
}

export function getCloudSecurityFinOpsMatrix(locale?: string): CloudSecFinOpsItem[] {
  return isArabicLocale(locale) ? CLOUD_SECURITY_FINOPS_MATRIX_AR : CLOUD_SECURITY_FINOPS_MATRIX;
}

export function getPrerequisiteSequenceRules(locale?: string): PrerequisiteSequenceRule[] {
  return isArabicLocale(locale) ? PREREQUISITE_SEQUENCE_RULES_AR : PREREQUISITE_SEQUENCE_RULES;
}

export function getRoadmap2027GapMatrix(locale?: string): DomainAuditSpec[] {
  return isArabicLocale(locale) ? ROADMAP_2027_GAP_MATRIX_AR : ROADMAP_2027_GAP_MATRIX;
}

export function getFoundationalGapsMatrix(locale?: string) {
  return isArabicLocale(locale) ? FOUNDATIONAL_GAPS_MATRIX_AR : FOUNDATIONAL_GAPS_MATRIX;
}

export function getOutOfScopeForFoundation(locale?: string): string[] {
  return isArabicLocale(locale) ? OUT_OF_SCOPE_FOR_FOUNDATION_AR : OUT_OF_SCOPE_FOR_FOUNDATION;
}

export function getSprintClosureInventory(locale?: string): SprintClosureItem[] {
  return isArabicLocale(locale) ? SPRINT_CLOSURE_INVENTORY_AR : SPRINT_CLOSURE_INVENTORY;
}
