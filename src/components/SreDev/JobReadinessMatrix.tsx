import React, { useMemo, useState } from 'react';
import {
  EVIDENCE_GATES_CAREER,
  EvidenceGateItem,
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
  const metrics = useMemo(() => computeDashboardMetrics(), []);

  const filtered = useMemo(() => {
    if (selectedGate === 'All') return EVIDENCE_GATES_CAREER;
    return EVIDENCE_GATES_CAREER.filter((g) => g.gateId === selectedGate);
  }, [selectedGate]);

  return (
    <div className="sre-dash">
      <DashboardTabs active="career" />

      <div className="sre-banner-standard">
        <div>
          <strong>Evidence-Gate Rule:</strong> Readiness is NEVER triggered by finishing a module title or watching videos. You unlock job applications only when all three checks pass: <strong>Execute + Explain + Troubleshoot</strong>.
        </div>
        <div className="sre-banner-meta">
          <span>Sample Reference Date: <strong>{MARKET_RESEARCH_SNAPSHOT_2026_12_12.pulledDate}</strong></span>
          <span>Scope: <strong>Purposive non-statistical snapshot ({MARKET_RESEARCH_SNAPSHOT_2026_12_12.fullDescriptionsAnalyzed} full JDs)</strong></span>
        </div>
        <ProgressBarCard
          label="Readiness Gates (R0–R5)"
          strictPct={metrics.gateSummary.strictPct}
          weightedPct={metrics.gateSummary.weightedPct}
          detail={`Unlocked: ${metrics.gateSummary.completed}/${metrics.gateSummary.total} Gates · Active Stage: Gate R0 Foundation Proof`}
        />
      </div>

      <div className="sre-toolbar">
        <div className="sre-filter-group" role="group" aria-label="Filter career readiness by Evidence Gate">
          {GATE_FILTERS.map((gate) => (
            <button
              key={gate}
              type="button"
              className={`button button--sm ${selectedGate === gate ? 'button--primary' : 'button--outline button--secondary'}`}
              onClick={() => setSelectedGate(gate)}
            >
              {gate}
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
              <strong>Target Roles:</strong> {g.targetRoles.join(' · ')}
            </div>
            <ul className="sre-compact-list" style={{ gap: '0.45rem' }}>
              <li><strong>Execute:</strong> {g.executeCheck}</li>
              <li><strong>Explain:</strong> {g.explainCheck}</li>
              <li><strong>Troubleshoot:</strong> {g.troubleshootCheck}</li>
              <li><strong>Reviewable Artifacts:</strong> {g.requiredArtifacts.join(' · ')}</li>
            </ul>
          </div>
          );
        })}
      </div>
    </div>
  );
};
