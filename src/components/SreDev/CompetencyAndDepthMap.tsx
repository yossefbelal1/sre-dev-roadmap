import React, { useMemo, useState } from 'react';
import {
  CAREER_DIFFERENTIATION_MATRIX,
  ENGINEERING_DEPTH_SCALE,
  SequencePlacementTag,
  TOP_TIER_COMPETENCY_MAP,
} from '../../data/sreDevData';

type PlacementFilter = 'All' | SequencePlacementTag;

const PLACEMENT_FILTERS: PlacementFilter[] = [
  'All',
  'Learn Now',
  'Introduce Conceptually',
  'Learn After Core',
  'Specialize Later',
];

export const CompetencyAndDepthMap: React.FC = () => {
  const [filter, setFilter] = useState<PlacementFilter>('All');

  const items = useMemo(() => {
    if (filter === 'All') return TOP_TIER_COMPETENCY_MAP;
    return TOP_TIER_COMPETENCY_MAP.filter((c) => c.placementTag === filter);
  }, [filter]);

  return (
    <div className="sre-dash">
      {/* 1. Six-Level Engineering Depth Scale (L1-L6) */}
      <div className="sre-card">
        <div className="sre-card-label">Six-Level Engineering Depth Taxonomy (Tool Mention != Mastery)</div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th>Level</th>
                <th>Operational Meaning</th>
                <th>Required Verification Bar</th>
                <th>Anti-Confusion Guardrail</th>
              </tr>
            </thead>
            <tbody>
              {ENGINEERING_DEPTH_SCALE.map((row) => (
                <tr key={row.code}>
                  <td><strong>{row.label}</strong></td>
                  <td>{row.definition}</td>
                  <td>{row.proofBar}</td>
                  <td className="sre-caveat">{row.antiConfusionRule}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* 2. Top-Tier 9-Area Competency Map */}
      <div className="sre-toolbar">
        <div className="sre-filter-group" role="group" aria-label="Filter 9 competency areas by timing">
          {PLACEMENT_FILTERS.map((tag) => (
            <button
              key={tag}
              type="button"
              className={`button button--sm ${filter === tag ? 'button--primary' : 'button--outline button--secondary'}`}
              onClick={() => setFilter(tag)}
            >
              {tag === 'All' ? 'All 9 Areas' : tag}
            </button>
          ))}
        </div>
      </div>

      <div className="sre-gates-grid">
        {items.map((comp) => (
          <div key={comp.id} className="sre-card sre-gate-card sre-comp-card">
            <div className="sre-list-head">
              <strong>{comp.area}</strong>
              <span className="sre-badge sre-badge--extension">{comp.placementTag}</span>
            </div>
            <ul className="sre-compact-list" style={{ gap: '0.45rem' }}>
              <li><strong>Why It Matters:</strong> {comp.whyItMatters}</li>
              <li><strong>When to Learn:</strong> {comp.whenToLearn}</li>
              <li><strong>Prerequisites:</strong> {comp.prerequisites}</li>
              <li><strong>Expected Depth:</strong> <code>{comp.expectedDepth}</code></li>
              <li><strong>Practical Evidence:</strong> {comp.practicalEvidence}</li>
              <li><strong>Career Relevance:</strong> {comp.careerRelevance}</li>
            </ul>
          </div>
        ))}
      </div>

      {/* 3. Five-Stage Evidence-Based Career Differentiation */}
      <div className="sre-card">
        <div className="sre-card-label">Evidence-Based Career Differentiation (Average -&gt; Top 1% Architect)</div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th>Engineering Tier</th>
                <th>Depth Range</th>
                <th>Core Engineering Identity</th>
                <th>Mandatory Evidence Artifacts</th>
                <th>What Separates This Tier</th>
              </tr>
            </thead>
            <tbody>
              {CAREER_DIFFERENTIATION_MATRIX.map((row) => (
                <tr key={row.tier}>
                  <td><strong>{row.tier}</strong></td>
                  <td><code>{row.depthRange}</code></td>
                  <td>{row.coreIdentity}</td>
                  <td>{row.mandatoryProofArtifacts.join(' · ')}</td>
                  <td className="sre-caveat">{row.whatSeparatesFromBelow}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
