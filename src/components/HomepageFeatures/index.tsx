import clsx from 'clsx';
import Heading from '@theme/Heading';
import Translate, { translate } from '@docusaurus/Translate';
import styles from './styles.module.css';
import Link from '@docusaurus/Link';

type FeatureItem = {
  title: JSX.Element;
  Svg: React.ComponentType<React.ComponentProps<'svg'>>;
  description: JSX.Element;
};

const FeatureList: FeatureItem[] = [
  {
    title: <Translate id="homepage.features.progressive.title">Progressive</Translate>,
    Svg: require('@site/static/img/dynamic-devops-roadmap-progressive.svg').default,
    description: (
      <Translate id="homepage.features.progressive.desc">
        Real-world experience that matches the job market using an MVP-style learning path works in phases. Acquire skills that employers value.
      </Translate>
    ),
  },
  {
    title: <Translate id="homepage.features.nonlinear.title">Non-Linear</Translate>,
    Svg: require('@site/static/img/dynamic-devops-roadmap-non-linear.svg').default,
    description: (
      <Translate id="homepage.features.nonlinear.desc">
        Landing jobs faster and more solid growth in less time than traditional methods. Get ahead of your peers with better strategies.
      </Translate>
    ),
  },
  {
    title: <Translate id="homepage.features.tshaped.title">T-Shaped</Translate>,
    Svg: require('@site/static/img/dynamic-devops-roadmap-t-shaped.svg').default,
    description: (
      <Translate id="homepage.features.tshaped.desc">
        Gaining depth of expertise and breadth of knowledge. Get into jobs like DevOps, DevSecOps, Cloud, SRE, Platform, DataOps, MLOps, and more.
      </Translate>
    ),
  },
];

function Feature({ title, Svg, description }: FeatureItem) {
  return (
    <div className={clsx('col col--4')}>
      <div className="text--center">
        <Svg className={styles.featureSvg} role="img" />
      </div>
      <div className="text--center padding-horiz--md">
        <Heading as="h3">{title}</Heading>
        <p>{description}</p>
      </div>
    </div>
  );
}

export default function HomepageFeatures(): JSX.Element {
  return (
    <div style={{ background: 'var(--ifm-color-light)' }}>
      <Heading as="h2" className={styles.featuresHeader} id="pillars">
        <Translate id="homepage.features.header">Dynamic DevOps Roadmap Pillars</Translate>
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
          title={translate({ id: 'homepage.features.methodologyTitle', message: 'Roadmap Methodology' })}
          className="button button--secondary button--lg"
          to="/foundations/introduction/"
        >
          <Translate id="homepage.features.methodologyBtn">Methodology</Translate>
        </Link>
      </div>
    </div>
  );
}
