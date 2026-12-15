import React, { useMemo, useState } from 'react';
import Translate, { translate } from '@docusaurus/Translate';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {
  getCareerDifferentiationMatrix,
  getEngineeringDepthScale,
  getPlacementTagLabel,
  getTopTierCompetencyMap,
  SequencePlacementTag,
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
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;

  const depthScale = useMemo(() => getEngineeringDepthScale(locale), [locale]);
  const allAreas = useMemo(() => getTopTierCompetencyMap(locale), [locale]);
  const differentiation = useMemo(() => getCareerDifferentiationMatrix(locale), [locale]);

  const items = useMemo(() => {
    if (filter === 'All') return allAreas;
    return allAreas.filter((c) => c.placementTag === filter);
  }, [allAreas, filter]);

  return (
    <div className="sre-dash">
      {/* 1. Six-Level Engineering Depth Scale (L1-L6) */}
      <div className="sre-card">
        <div className="sre-card-label">
          <Translate id="sreDev.competency.depthTitle">
            Six-Level Engineering Depth Taxonomy (Tool Mention != Mastery)
          </Translate>
        </div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th><Translate id="sreDev.competency.colLevel">Level</Translate></th>
                <th><Translate id="sreDev.competency.colMeaning">Operational Meaning</Translate></th>
                <th><Translate id="sreDev.competency.colProofBar">Required Verification Bar</Translate></th>
                <th><Translate id="sreDev.competency.colAntiConfusion">Anti-Confusion Guardrail</Translate></th>
              </tr>
            </thead>
            <tbody>
              {depthScale.map((row) => (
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
        <div
          className="sre-filter-group"
          role="group"
          aria-label={translate({
            id: 'sreDev.competency.filterAria',
            message: 'Filter 9 competency areas by timing',
          })}
        >
          {PLACEMENT_FILTERS.map((tag) => (
            <button
              key={tag}
              type="button"
              className={`button button--sm ${filter === tag ? 'button--primary' : 'button--outline button--secondary'}`}
              onClick={() => setFilter(tag)}
            >
              {tag === 'All'
                ? translate({ id: 'sreDev.competency.filterAll', message: 'All 9 Areas' })
                : getPlacementTagLabel(tag, locale)}
            </button>
          ))}
        </div>
      </div>

      <div className="sre-gates-grid">
        {items.map((comp) => (
          <div key={comp.id} className="sre-card sre-gate-card sre-comp-card">
            <div className="sre-list-head">
              <strong>{comp.area}</strong>
              <span className="sre-badge sre-badge--extension">
                {getPlacementTagLabel(comp.placementTag, locale)}
              </span>
            </div>
            <ul className="sre-compact-list" style={{ gap: '0.45rem' }}>
              <li><strong><Translate id="sreDev.competency.whyMatters">Why It Matters:</Translate></strong> {comp.whyItMatters}</li>
              <li><strong><Translate id="sreDev.competency.whenLearn">When to Learn:</Translate></strong> {comp.whenToLearn}</li>
              <li><strong><Translate id="sreDev.competency.prereqs">Prerequisites:</Translate></strong> {comp.prerequisites}</li>
              <li><strong><Translate id="sreDev.competency.expectedDepth">Expected Depth:</Translate></strong> <code>{comp.expectedDepth}</code></li>
              <li><strong><Translate id="sreDev.competency.evidence">Practical Evidence:</Translate></strong> {comp.practicalEvidence}</li>
              <li><strong><Translate id="sreDev.competency.career">Career Relevance:</Translate></strong> {comp.careerRelevance}</li>
            </ul>
          </div>
        ))}
      </div>

      {/* 3. Five-Stage Evidence-Based Career Differentiation */}
      <div className="sre-card">
        <div className="sre-card-label">
          <Translate id="sreDev.competency.diffTitle">
            Evidence-Based Career Differentiation (Average -&gt; Top 1% Architect)
          </Translate>
        </div>
        <div className="sre-table-wrap">
          <table className="sre-table">
            <thead>
              <tr>
                <th><Translate id="sreDev.competency.colTier">Engineering Tier</Translate></th>
                <th><Translate id="sreDev.competency.colDepthRange">Depth Range</Translate></th>
                <th><Translate id="sreDev.competency.colIdentity">Core Engineering Identity</Translate></th>
                <th><Translate id="sreDev.competency.colArtifacts">Mandatory Evidence Artifacts</Translate></th>
                <th><Translate id="sreDev.competency.colSeparates">What Separates This Tier</Translate></th>
              </tr>
            </thead>
            <tbody>
              {differentiation.map((row) => (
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
