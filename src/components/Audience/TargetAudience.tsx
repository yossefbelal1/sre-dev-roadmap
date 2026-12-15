import React from 'react';
import { translate } from '@docusaurus/Translate';
import { toggleDevopsSections } from './AudienceUtils';
import { audienceTopicsHook } from './AudienceTopicsHook';
import styles from './Audience.module.css';

type Role = 'devops' | 'software' | 'all';

interface AudienceProps {
  roles: Role[];
}

const TargetAudience: React.FC<AudienceProps> = ({ roles }) => {
  const [checked, setChecked] = audienceTopicsHook();

  const rolesMap: Record<Role, { name: string; details: string }> = {
    devops: {
      name: translate({ id: 'audience.role.devops.name', message: 'DevOps Roles' }),
      details: translate({
        id: 'audience.role.devops.details',
        message:
          'A DevOps Role streamlines software delivery by automating development and operations processes, focusing on CI/CD, infrastructure, and system reliability. Example: DevOps Engineer, Cloud Engineer, Platform Engineer, SRE, etc.',
      }),
    },
    software: {
      name: translate({ id: 'audience.role.software.name', message: 'Software Roles' }),
      details: translate({
        id: 'audience.role.software.details',
        message:
          'A Software Role designs, builds, and maintains software solutions applying engineering principles to meet user and business needs. Example: Software Engineer, Developer, Backend, Frontend, etc.',
      }),
    },
    all: {
      name: translate({ id: 'audience.role.all.name', message: 'All Roles' }),
      details: translate({
        id: 'audience.role.all.details',
        message:
          'All roles who works in software production (e.g., Software Roles, DevOps Roles, and other roles like Product Roles).',
      }),
    },
  };

  const handleAudienceClick = (role: Role): void => {
    if (!roles.includes('all')) {
      toggleDevopsSections(!checked);
      setChecked(!checked);
    }
  };

  return (
    <div className={styles.audienceRole}>
      {roles.map((role) => (
        <button
          key={role}
          title={rolesMap[role].details}
          className={`${styles.audienceRole} ${role}`}
          onClick={() => handleAudienceClick(role)}
        >
          {rolesMap[role].name}
        </button>
      ))}
    </div>
  );
};

export default TargetAudience;
