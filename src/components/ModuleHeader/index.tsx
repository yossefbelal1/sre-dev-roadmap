import Link from '@docusaurus/Link';
import Translate, { translate } from '@docusaurus/Translate';
import { AudienceSwitch } from '../Audience';
import styles from './styles.module.css';

const ModuleHeader = () => {
  return (
    <div className={styles.moduleHeader}>
      <span className={styles.backToIndex}>
        <Link
          title={translate({ id: 'moduleHeader.backToIndexTitle', message: 'Back to the roadmap index page.' })}
          to="/getting-started#roadmap-index"
        >
          <Translate id="moduleHeader.backToIndex">Back to roadmap index</Translate>
        </Link>
      </span>
      <span>
        <AudienceSwitch />
      </span>
    </div>
  );
};

export default ModuleHeader;
