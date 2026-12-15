import clsx from 'clsx';
import Heading from '@theme/Heading';
import Link from '@docusaurus/Link';
import Translate, { translate } from '@docusaurus/Translate';
import styles from './styles.module.css';

type FeatureItem = {
  description: JSX.Element;
};

const FeatureList: FeatureItem[] = [
  {
    description: (
      <ul className={styles.featuresList}>
        <li>
          <Translate id="homepage.text.col1.item1">
            The main audience of Dynamic DevOps Roadmap is DevOps Engineer role (like DevOps, Cloud, Platform, SRE).
          </Translate>
        </li>
        <li>
          <Translate id="homepage.text.col1.item2">
            Yet, it's still helpful for all software engineers, such as Frontend, Backend, QA, etc., to learn and use DevOps methodologies in daily work.
          </Translate>
        </li>
      </ul>
    ),
  },
  {
    description: (
      <ul className={styles.featuresList}>
        <li>
          <Translate id="homepage.text.col2.item1">
            The Dynamic DevOps Roadmap follows a "Guided Learning" model, which puts learners at the heart of the learning journey.
          </Translate>
        </li>
        <li>
          <Translate id="homepage.text.col2.item2">
            It supports the learner's journey towards understanding the DevOps problems and hands-on application without spoon-feeding.
          </Translate>
        </li>
      </ul>
    ),
  },
  {
    description: (
      <ul className={styles.featuresList}>
        <li>
          <Translate id="homepage.text.col3.item1">
            Simply put, you cannot start a DevOps position by merely learning the tools! It didn't work in the past and will not work in the future!
          </Translate>
        </li>
        <li>
          <Translate id="homepage.text.col3.item2">
            It's even more complicated in an early career without much previous software industry experience (like Dev or Ops).
          </Translate>
        </li>
      </ul>
    ),
  },
];

function Feature({ description }: FeatureItem) {
  return (
    <div className={clsx('col col--4')}>
      <div className="padding-horiz--md" style={{ textAlign: 'start' }}>
        <div>{description}</div>
      </div>
    </div>
  );
}

export default function HomepageFeaturesText(): JSX.Element {
  return (
    <>
      <div style={{ background: 'var(--ifm-color-light)' }}>
        <Heading as="h2" className={styles.featuresHeader} id="summary">
          <Translate id="homepage.text.header">Dynamic DevOps Roadmap in Nutshell</Translate>
        </Heading>
        <section className={styles.features}>
          <div className="container">
            <div className="row">
              {FeatureList.map((props, idx) => (
                <Feature key={idx} {...props} />
              ))}
            </div>
          </div>
        </section>
        <div className="featuresButton">
          <Link
            title={translate({ id: 'homepage.text.moreDetailsTitle', message: 'Getting Started' })}
            className="button button--secondary button--lg"
            to="/getting-started"
          >
            <Translate id="homepage.text.moreDetailsBtn">More Details →</Translate>
          </Link>
        </div>
      </div>
    </>
  );
}
