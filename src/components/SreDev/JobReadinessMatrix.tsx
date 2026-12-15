import React, { useMemo, useState } from 'react';
import Translate, { translate } from '@docusaurus/Translate';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {
  EvidenceGateItem,
  getEvidenceGatesCareer,
  MARKET_RESEARCH_SNAPSHOT_2026_12_12,
  PROGRESS_LEDGER,
} from '../../data/sreDevData';
import { computeDashboardMetrics } from '../../data/progressMetrics';
import { StatusBadge } from './Badges';
import { DashboardTabs, ProgressBarCard } from './DashboardTabs';

type GateFilter = 'All' | EvidenceGateItem['gateId'];

const GATE_FILTERS: GateFilter[] = ['All', 'Gate R0', 'Gate R1', 'Gate R2', 'Gate R3', 'Gate R4', 'Gate R5'];

export const JobReadinessMatrix: React.FC = () => {
  const [selectedGate, setSelectedGate] = useState<GateFilter>('All');
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;
  const metrics = useMemo(() => computeDashboardMetrics(), []);
  const gatesList = useMemo(() => getEvidenceGatesCareer(locale), [locale]);

  const filtered = useMemo(() => {
    if (selectedGate === 'All') return gatesList;
    return gatesList.filter((g) => g.gateId === selectedGate);
  }, [gatesList, selectedGate]);

  return (
    <div className="sre-dash">
      <DashboardTabs active="career" />

      <div className="sre-banner-standard">
        <div>
          <Translate
            id="sreDev.career.bannerRule"
            values={{
              ruleTitle: (
                <strong>
                  <Translate id="sreDev.career.bannerRuleTitle">Evidence-Gate Rule:</Translate>
                </strong>
              ),
              checksBold: (
                <strong>
                  <Translate id="sreDev.career.bannerChecks">Execute + Explain + Troubleshoot</Translate>
                </strong>
              ),
            }}
          >
            {
              '{ruleTitle} Readiness is NEVER triggered by finishing a module title or watching videos. You unlock job applications only when all three checks pass: {checksBold}.'
            }
          </Translate>
        </div>
        <div className="sre-banner-meta">
          <span>
            <Translate id="sreDev.career.sampleDate">Sample Reference Date:</Translate>{' '}
            <strong>{MARKET_RESEARCH_SNAPSHOT_2026_12_12.pulledDate}</strong>
          </span>
          <span>
            <Translate id="sreDev.career.scopeLabel">Scope:</Translate>{' '}
            <strong>
              <Translate
                id="sreDev.career.scopeValue"
                values={{ count: MARKET_RESEARCH_SNAPSHOT_2026_12_12.fullDescriptionsAnalyzed }}
              >
                {'Purposive non-statistical snapshot ({count} full JDs)'}
              </Translate>
            </strong>
          </span>
        </div>
        <ProgressBarCard
          label={translate({ id: 'sreDev.career.gatesProgressLabel', message: 'Readiness Gates (R0–R5)' })}
          strictPct={metrics.gateSummary.strictPct}
          weightedPct={metrics.gateSummary.weightedPct}
          detail={translate(
            {
              id: 'sreDev.career.gatesProgressDetail',
              message: 'Unlocked: {completed}/{total} Gates · Active Stage: Gate R0 Foundation Proof',
            },
            { completed: metrics.gateSummary.completed, total: metrics.gateSummary.total },
          )}
        />
      </div>

      <div className="sre-toolbar">
        <div
          className="sre-filter-group"
          role="group"
          aria-label={translate({
            id: 'sreDev.career.filterAria',
            message: 'Filter career readiness by Evidence Gate',
          })}
        >
          {GATE_FILTERS.map((gate) => (
            <button
              key={gate}
              type="button"
              className={`button button--sm ${selectedGate === gate ? 'button--primary' : 'button--outline button--secondary'}`}
              onClick={() => setSelectedGate(gate)}
            >
              {gate === 'All'
                ? translate({ id: 'sreDev.filter.all', message: 'All' })
                : gate}
            </button>
          ))}
        </div>
      </div>

      <div className="sre-gates-grid">
        {filtered.map((g) => {
          const gateLedgerId = g.gateId.toLowerCase().replace(/\s+/g, '-');
          const gateItem = PROGRESS_LEDGER.items.find((i) => i.id === gateLedgerId);
          return (
            <div key={g.gateId} className="sre-card sre-gate-card">
              <div className="sre-list-head">
                <strong>{g.gateId}: {g.title}</strong>
                <div className="sre-badge-row" style={{ marginTop: 0 }}>
                  {gateItem && <StatusBadge status={gateItem.status} />}
                  <span className="sre-badge sre-badge--extension">{g.applicationWindow}</span>
                </div>
              </div>
              <div className="sre-mini-meta" style={{ marginBottom: '0.6rem' }}>
                <strong><Translate id="sreDev.career.targetRoles">Target Roles:</Translate></strong>{' '}
                {g.targetRoles.join(' · ')}
              </div>
              <ul className="sre-compact-list" style={{ gap: '0.45rem' }}>
                <li><strong><Translate id="sreDev.career.execute">Execute:</Translate></strong> {g.executeCheck}</li>
                <li><strong><Translate id="sreDev.career.explain">Explain:</Translate></strong> {g.explainCheck}</li>
                <li><strong><Translate id="sreDev.career.troubleshoot">Troubleshoot:</Translate></strong> {g.troubleshootCheck}</li>
                <li><strong><Translate id="sreDev.career.artifacts">Reviewable Artifacts:</Translate></strong> {g.requiredArtifacts.join(' · ')}</li>
              </ul>
            </div>
          );
        })}
      </div>
    </div>
  );
};
