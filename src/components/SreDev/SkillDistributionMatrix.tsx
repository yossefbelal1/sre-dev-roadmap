import React, { useMemo, useState } from 'react';
import Translate, { translate } from '@docusaurus/Translate';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {
  getDepthLabel,
  getDomainLabel,
  getSkillDistributionCatalog,
  getTrackLabel,
  LearningDepth,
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
  const { i18n } = useDocusaurusContext();
  const locale = i18n.currentLocale;

  const catalog = useMemo(() => getSkillDistributionCatalog(locale), [locale]);

  const rows = useMemo(() => {
    return catalog.filter((item) => {
      const okDomain = domain === 'All' || item.domain === domain;
      const okDepth = depth === 'All' || item.depth === depth;
      return okDomain && okDepth;
    });
  }, [catalog, domain, depth]);

  return (
    <div className="sre-dash">
      <div className="sre-toolbar">
        <div
          className="sre-filter-group"
          role="group"
          aria-label={translate({
            id: 'sreDev.skills.domainAria',
            message: 'Filter skills by engineering domain',
          })}
        >
          {DOMAIN_FILTERS.map((d) => (
            <button
              key={d}
              type="button"
              className={`button button--sm ${domain === d ? 'button--primary' : 'button--outline button--secondary'}`}
              onClick={() => setDomain(d)}
            >
              {d === 'All'
                ? translate({ id: 'sreDev.skills.allDomains', message: 'All Domains' })
                : getDomainLabel(d, locale)}
            </button>
          ))}
        </div>
        <div
          className="sre-filter-group"
          role="group"
          aria-label={translate({
            id: 'sreDev.skills.depthAria',
            message: 'Filter skills by learning depth',
          })}
        >
          {DEPTH_FILTERS.map((lv) => (
            <button
              key={lv}
              type="button"
              className={`button button--sm ${depth === lv ? 'button--primary' : 'button--outline button--secondary'}`}
              onClick={() => setDepth(lv)}
            >
              {lv === 'All'
                ? translate({ id: 'sreDev.skills.allDepths', message: 'All Depths' })
                : getDepthLabel(lv, locale).short}
            </button>
          ))}
        </div>
      </div>

      <div className="sre-table-wrap">
        <table className="sre-table">
          <thead>
            <tr>
              <th><Translate id="sreDev.skills.colSkill">Skill / Tool Category</Translate></th>
              <th><Translate id="sreDev.skills.colDomainStage">Domain &amp; Stage</Translate></th>
              <th><Translate id="sreDev.skills.colTrack">Track</Translate></th>
              <th><Translate id="sreDev.skills.colDepth">Learning Depth</Translate></th>
              <th><Translate id="sreDev.skills.colRationale">Engineering Rationale &amp; Bloat Guardrail</Translate></th>
            </tr>
          </thead>
          <tbody>
            {rows.map((item) => (
              <tr key={item.skill} className="sre-skill-row">
                <td><strong>{item.skill}</strong></td>
                <td>
                  <code>{getDomainLabel(item.domain, locale)}</code> · {item.stage}
                </td>
                <td>
                  {item.track === 'Post-Core Specialization' ? (
                    <span className="sre-badge sre-badge--future">
                      🚀 {getTrackLabel('Post-Core Specialization', locale)}
                    </span>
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
