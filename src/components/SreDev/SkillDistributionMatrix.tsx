import React, { useMemo, useState } from 'react';
import {
  LearningDepth,
  SKILL_DISTRIBUTION_CATALOG,
  SkillDistributionItem,
} from '../../data/sreDevData';
import { DepthBadge, TrackBadge } from './Badges';

const DOMAIN_FILTERS: Array<'All' | SkillDistributionItem['domain']> = [
  'All',
  'Platform',
  'SRE',
  'AI-Era',
  'AI Infra',
];

const DEPTH_FILTERS: Array<'All' | LearningDepth> = [
  'All',
  'Hands-on',
  'Understand',
  'Awareness',
  'Deferred',
];

export const SkillDistributionMatrix: React.FC<{ defaultDomain?: 'All' | SkillDistributionItem['domain'] }> = ({
  defaultDomain = 'All',
}) => {
  const [domain, setDomain] = useState<'All' | SkillDistributionItem['domain']>(defaultDomain);
  const [depth, setDepth] = useState<'All' | LearningDepth>('All');

  const rows = useMemo(() => {
    return SKILL_DISTRIBUTION_CATALOG.filter((item) => {
      const okDomain = domain === 'All' || item.domain === domain;
      const okDepth = depth === 'All' || item.depth === depth;
      return okDomain && okDepth;
    });
  }, [domain, depth]);

  return (
    <div className="sre-dash">
      <div className="sre-toolbar">
        <div className="sre-filter-group" role="group" aria-label="Filter skills by engineering domain">
          {DOMAIN_FILTERS.map((d) => (
            <button
              key={d}
              type="button"
              className={`button button--sm ${domain === d ? 'button--primary' : 'button--outline button--secondary'}`}
              onClick={() => setDomain(d)}
            >
              {d === 'All' ? 'All Domains' : d}
            </button>
          ))}
        </div>
        <div className="sre-filter-group" role="group" aria-label="Filter skills by learning depth">
          {DEPTH_FILTERS.map((lv) => (
            <button
              key={lv}
              type="button"
              className={`button button--sm ${depth === lv ? 'button--primary' : 'button--outline button--secondary'}`}
              onClick={() => setDepth(lv)}
            >
              {lv === 'All' ? 'All Depths' : lv}
            </button>
          ))}
        </div>
      </div>

      <div className="sre-table-wrap">
        <table className="sre-table">
          <thead>
            <tr>
              <th>Skill / Tool Category</th>
              <th>Domain &amp; Stage</th>
              <th>Track</th>
              <th>Learning Depth</th>
              <th>Engineering Rationale &amp; Bloat Guardrail</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((item) => (
              <tr key={item.skill} className="sre-skill-row">
                <td><strong>{item.skill}</strong></td>
                <td>
                  <code>{item.domain}</code> · {item.stage}
                </td>
                <td>
                  {item.track === 'Post-Core Specialization' ? (
                    <span className="sre-badge sre-badge--future">🚀 Post-Core Only</span>
                  ) : (
                    <TrackBadge track={item.track} />
                  )}
                </td>
                <td><DepthBadge depth={item.depth} /></td>
                <td>{item.rationale}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
