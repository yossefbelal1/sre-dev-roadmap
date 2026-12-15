import React, { useMemo } from 'react';
import Link from '@docusaurus/Link';
import Translate, { translate } from '@docusaurus/Translate';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import { PROGRESS_LEDGER } from '../../data/progressLedger';
import { computeDashboardMetrics } from '../../data/progressMetrics';
import { getCoreModuleProgress, getStatusLabel } from '../../data/sreDevData';
import { StatusBadge } from '../SreDev/Badges';

const MODULE_SUMMARIES_EN: Record<number, { shortGoal: string; focus: string }> = {
  1: {
    shortGoal: 'DevOps paradigm, SDLC, Agile, Change Management, DevSecOps Pillars & T-Shaped skills.',
    focus: 'Software Production 50% · DevOps Methodology 50%',
  },
  2: {
    shortGoal: 'Python fundamentals, dev tooling, Git basics, Linux, CLI tools, Bash & Docker basics.',
    focus: 'Code 40% · Operating System 40% · Containers 20%',
  },
  3: {
    shortGoal: 'Requirements, modularity, QA/unit tests, Docker best practices, GitHub Actions & CI gates.',
    focus: 'Planning 12.5% · Code 37.5% · Containers 12.5% · CI 37.5%',
  },
  4: {
    shortGoal: 'Twelve-Factor App, REST APIs, CI best practices, Kubernetes core, Observability, CD & Cloud.',
    focus: 'Planning 12.5% · Code 25% · K8s 12.5% · Observability 12.5% · CD 25% · Infra 12.5%',
  },
  5: {
    shortGoal: 'External systems, integration tests, IaC & Terraform, K8s config, Log aggregation & CD best practices.',
    focus: 'Planning 12.5% · Code 25% · Infra 25% · Containers 12.5% · Observability 12.5% · CD 12.5%',
  },
  6: {
    shortGoal: 'Retrospectives, performance optimization, supply chain security, multi-env, Operators & GitOps.',
    focus: 'Planning · Code · Infra · Containers · CI · CD · GitOps (Argo CD)',
  },
  7: {
    shortGoal: 'Standalone MVP Capstone combining requirements, planning, full implementation, and review.',
    focus: 'Requirements 20% · Planning 15% · Implementation 40% · Review 25%',
  },
};

const MODULE_SUMMARIES_AR: Record<number, { shortGoal: string; focus: string }> = {
  1: {
    shortGoal: 'نموذج DevOps، دورة SDLC، منهجية Agile، إدارة التغيير، ركائز DevSecOps ومهارات T-Shaped.',
    focus: 'إنتاج البرمجيات 50% · منهجية DevOps 50%',
  },
  2: {
    shortGoal: 'أساسيات Python، أدوات التطوير، Git، Linux، أدوات سطر الأوامر، Bash وأساسيات Docker.',
    focus: 'البرمجة 40% · نظام التشغيل 40% · الحاويات 20%',
  },
  3: {
    shortGoal: 'المتطلبات، نمطية الكود، اختبارات الوحدة والجودة، أفضل ممارسات Docker وGitHub Actions وبوابات CI.',
    focus: 'التخطيط 12.5% · البرمجة 37.5% · الحاويات 12.5% · CI 37.5%',
  },
  4: {
    shortGoal: 'منهجية Twelve-Factor App، REST APIs، أفضل ممارسات CI، جوهر Kubernetes، المراقبة، CD والسحابة.',
    focus: 'التخطيط 12.5% · البرمجة 25% · K8s 12.5% · المراقبة 12.5% · CD 25% · البنية 12.5%',
  },
  5: {
    shortGoal: 'الأنظمة الخارجية، اختبارات التكامل، Terraform IaC، تهيئة K8s، تجميع السجلات وأفضل ممارسات CD.',
    focus: 'التخطيط 12.5% · البرمجة 25% · البنية 25% · الحاويات 12.5% · المراقبة 12.5% · CD 12.5%',
  },
  6: {
    shortGoal: 'مراجعات Agile، تحسين الأداء، أمن سلسلة التوريد، تعدد البيئات، المشغلات وGitOps.',
    focus: 'التخطيط · البرمجة · البنية · الحاويات · CI · CD · GitOps (Argo CD)',
  },
  7: {
    shortGoal: 'مشروع تخرج MVP مستقل يجمع المتطلبات والتخطيط والتنفيذ الكامل والمراجعة.',
    focus: 'المتطلبات 20% · التخطيط 15% · التنفيذ 40% · المراجعة 25%',
  },
};

export const RoadmapOverview: React.FC = () => {
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const isAr = locale === 'ar';
  const metrics = useMemo(() => computeDashboardMetrics(), []);
  const { overallRoadmapSummary, extensionSummary, moduleBreakdowns, supportingItems } = metrics;
  const activeSupporting = supportingItems.find((s) => s.id === 'm2-python-libs-recall');
  const localizedModules = useMemo(() => getCoreModuleProgress(locale), [locale]);
  const summaries = isAr ? MODULE_SUMMARIES_AR : MODULE_SUMMARIES_EN;

  return (
    <section
      className="rm-overview"
      aria-label={translate({
        id: 'roadmap.overview.aria',
        message: 'Dynamic DevOps Roadmap Overview',
      })}
    >
      <div className="rm-hero-summary">
        <div className="rm-hero-summary__top">
          <div>
            <span className="rm-eyebrow">
              <Translate id="roadmap.overview.eyebrow">
                Official Dynamic DevOps Roadmap (Modules 1–7)
              </Translate>
            </span>
            <h2 className="rm-hero-summary__title">
              <Translate
                id="roadmap.overview.heroTitle"
                values={{
                  pct: overallRoadmapSummary.strictPct,
                  completed: overallRoadmapSummary.completed,
                  total: overallRoadmapSummary.total,
                }}
              >
                {'Official Progress: {pct}% ({completed}/{total} Reviewed Sections)'}
              </Translate>
            </h2>
            <p className="rm-hero-summary__sub">
              <Translate
                id="roadmap.overview.heroSub"
                values={{
                  studied: overallRoadmapSummary.studied,
                  total: overallRoadmapSummary.total,
                }}
              >
                {
                  'Official Roadmap percentage tracks only reviewed/completed official Sections (Study → Adaptive Section Assessment → Review). Studied sections ({studied}/{total}) are tracked separately from understanding/review, and SRE Dev Extension progress is shown in its own counter below.'
                }
              </Translate>
            </p>
          </div>
          <div className="rm-hero-summary__actions">
            <Link className="button button--primary" to="/sre-dev">
              <Translate id="roadmap.overview.btnDashboard">SRE Dev Dashboard</Translate>
            </Link>
            <Link className="button button--secondary" to="/foundations/module-02">
              <Translate id="roadmap.overview.btnResumeM2">Resume Module 2</Translate>
            </Link>
          </div>
        </div>

        <div
          className="rm-bar-track"
          aria-label={translate({
            id: 'roadmap.overview.barAria',
            message: 'Overall Roadmap Section Progress',
          })}
        >
          <div
            className="rm-bar-fill"
            style={{ width: `${Math.max(overallRoadmapSummary.strictPct, 2)}%` }}
          />
        </div>

        <div className="rm-hero-meta">
          <span>
            <Translate id="roadmap.overview.metaStudied">Studied:</Translate>{' '}
            <strong>{overallRoadmapSummary.studied}/{overallRoadmapSummary.total}</strong> ({overallRoadmapSummary.studiedPct}%)
          </span>
          <span>
            <Translate id="roadmap.overview.metaReviewed">Reviewed / Mastered:</Translate>{' '}
            <strong>{overallRoadmapSummary.completed}/{overallRoadmapSummary.total}</strong> ({overallRoadmapSummary.strictPct}%)
          </span>
          <span>
            <Translate id="roadmap.overview.metaInProgress">In Progress:</Translate>{' '}
            <strong>{overallRoadmapSummary.inProgress}</strong>
          </span>
          <span>
            <Translate id="roadmap.overview.metaNeedsReview">Needs Review:</Translate>{' '}
            <strong>{overallRoadmapSummary.needsReview}</strong>
          </span>
          <span>
            <Translate id="roadmap.overview.metaExt">SRE Dev Extension:</Translate>{' '}
            <strong>{extensionSummary.completed}/{extensionSummary.total} ({extensionSummary.strictPct}%)</strong>
          </span>
          <span>
            <Translate id="roadmap.overview.metaBaseline">Baseline Date:</Translate>{' '}
            <strong>{PROGRESS_LEDGER.last_updated}</strong>
          </span>
        </div>

        {activeSupporting && (
          <div className="rm-checkpoint-strip">
            <span className="rm-checkpoint-label">
              <Translate id="roadmap.overview.nextStepLabel">Exact Next Learning Step:</Translate>
            </span>
            <span>
              {isAr
                ? 'المختبر العملي المتكامل لمكتبات Python للـ DevOps (os, json, subprocess, requests)'
                : activeSupporting.title}
            </span>
            <StatusBadge status={activeSupporting.status} />
          </div>
        )}
      </div>

      <div className="rm-modules-grid">
        {moduleBreakdowns.map((bd) => {
          const info = summaries[bd.moduleNum];
          const localizedMod = localizedModules.find((m) => m.id === bd.moduleNum);
          const title =
            localizedMod?.title ??
            bd.moduleItem?.title ??
            translate({ id: 'roadmap.overview.moduleNumTitle', message: 'Module {num}' }, { num: bd.moduleNum });
          return (
            <article key={bd.moduleId} className="rm-module-card">
              <div className="rm-module-card__head">
                <span className="rm-module-num">
                  <Translate id="roadmap.overview.moduleBadge" values={{ num: bd.moduleNum }}>
                    {'Module {num}'}
                  </Translate>
                </span>
                <StatusBadge status={bd.status} />
              </div>

              <h3 className="rm-module-card__title">{title}</h3>
              {info && <p className="rm-module-card__desc">{info.shortGoal}</p>}

              <div className="rm-module-card__progress">
                <div className="rm-progress-row">
                  <span><Translate id="roadmap.overview.officialSectionsLabel">Official Sections (Reviewed)</Translate></span>
                  <strong>
                    {bd.sectionSummary.completed}/{bd.sectionSummary.total} ({bd.sectionSummary.strictPct}%)
                  </strong>
                </div>
                <div className="rm-bar-track rm-bar-track--sm">
                  <div
                    className="rm-bar-fill"
                    style={{
                      width: `${bd.sectionSummary.strictPct > 0 ? bd.sectionSummary.strictPct : 0}%`,
                    }}
                  />
                </div>
                <div className="rm-progress-subrow">
                  <span>
                    <Translate id="roadmap.overview.metaStudied">Studied:</Translate> {bd.sectionSummary.studied}/{bd.sectionSummary.total}
                    {bd.subtopicCoverage.total > 0
                      ? ` · ${translate({ id: 'roadmap.overview.subtopicsLabel', message: 'Subtopics:' })} ${bd.subtopicCoverage.checked}/${bd.subtopicCoverage.total}`
                      : ''}
                  </span>
                  <span>
                    <Translate id="roadmap.overview.trackBExtLabel">Track B Extension:</Translate> {bd.extensionSummary.completed}/{bd.extensionSummary.total}
                    {bd.extensionSummary.needsReview > 0
                      ? ` (${bd.extensionSummary.needsReview} ${getStatusLabel('Needs Review', locale)})`
                      : ''}
                  </span>
                </div>
              </div>

              <div
                className="rm-gate-chips"
                aria-label={translate(
                  { id: 'roadmap.overview.workflowAria', message: 'Module {num} learning workflow' },
                  { num: bd.moduleNum },
                )}
              >
                <span className="rm-gate-chip">
                  <Translate id="roadmap.overview.chipQuiz">Quiz:</Translate>{' '}
                  <strong>
                    {bd.quizItem
                      ? getStatusLabel(bd.quizItem.status, locale)
                      : getStatusLabel('Not Applicable', locale)}
                  </strong>
                </span>
                {bd.interviewItem && (
                  <span className="rm-gate-chip">
                    <Translate id="roadmap.overview.chipInterview">Interview:</Translate>{' '}
                    <strong>{getStatusLabel(bd.interviewItem.status, locale)}</strong>
                  </span>
                )}
                {bd.officialPracticalLabs.length > 0 && (
                  <span className="rm-gate-chip">
                    <Translate id="roadmap.overview.chipOfficialLabs">Official Labs:</Translate>{' '}
                    <strong>{bd.officialPracticalLabs.filter((l) => l.status === 'Completed').length}/{bd.officialPracticalLabs.length}</strong>
                  </span>
                )}
                {bd.extensionLabs.length > 0 && (
                  <span className="rm-gate-chip">
                    <Translate id="roadmap.overview.chipTrackBLabs">Track B Labs:</Translate>{' '}
                    <strong>{bd.extensionLabs.filter((l) => l.status === 'Completed').length}/{bd.extensionLabs.length}</strong>
                  </span>
                )}
                {bd.hiveboxItem && (
                  <span className="rm-gate-chip">
                    <Translate id="roadmap.overview.chipHivebox" values={{ num: bd.moduleNum }}>
                      {'HiveBox P{num}:'}
                    </Translate>{' '}
                    <strong>{getStatusLabel(bd.hiveboxItem.status, locale)}</strong>
                  </span>
                )}
              </div>

              {bd.governanceNote && (
                <div className="rm-gov-note">
                  <strong>
                    <Translate
                      id="roadmap.overview.govNoteLabel"
                      values={{ status: getStatusLabel(bd.governanceNote.status, locale) }}
                    >
                      {'Repo Governance Note ({status}):'}
                    </Translate>
                  </strong>{' '}
                  {bd.governanceNote.note}
                </div>
              )}

              {info && <div className="rm-module-card__focus">{info.focus}</div>}

              <div className="rm-module-card__footer">
                <Link className="button button--sm button--primary rm-open-btn" to={bd.route}>
                  <Translate id="roadmap.overview.openModuleBtn">Open Module →</Translate>
                </Link>
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
};
