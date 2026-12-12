import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import HomepageFeatures from '@site/src/components/HomepageFeatures';
import HomepageFeaturesText from '@site/src/components/HomepageFeaturesText';
import HomepageFeaturesModules from '@site/src/components/HomepageFeaturesModules';
import Heading from '@theme/Heading';
import styles from './index.module.css';

function HomepageHeader() {
  const { siteConfig } = useDocusaurusContext();
  return (
    <header className={clsx('hero hero--primary', styles.heroBanner)}>
      <div className="container">
        <Link title="Roadmap Get Started"
          aria-label="Get started page" href="/getting-started">
          <img title="Roadmap Modules" alt="Dynamic DevOps Roadmap Modules"
            src={useBaseUrl('/img/dynamic-devops-roadmap-modules-homepage.png')} width="90%" />
        </Link>
        <Heading as="h1" className="hero__title">
          {siteConfig.title}
        </Heading>
        <p className="hero__subtitle" style={{fontWeight: '600'}}>{siteConfig.tagline}</p>
        <p className="hero__subtitle">{String(siteConfig.customFields?.description ?? '')}</p>
        <div className={clsx(styles.buttons, 'hero-buttons')}>
          <Link title="Roadmap Get Started"
            className="button button--secondary button--lg"
            to="/getting-started">
            ⭐ Walkthrough
          </Link>
          <Link title="Roadmap Quick Start"
            className="button button--primary-right button--lg" to="/foundations">
            ⚡ Quick Start
          </Link>
          <Link title="Roadmap FAQ"
            className="button button--primary-right button--lg" to="/faq">
            💬 FAQ
          </Link>
        </div>
      </div>
    </header>
  );
}

export default function Home(): JSX.Element {
  const { siteConfig } = useDocusaurusContext();
  return (
    <Layout
      title={`A FREE Pragmatic DevOps learning`}
      description="A FREE pragmatic DevOps learning to kickstart your DevOps career in the Cloud Native era following the Agile MVP style! (also mentorship and bootcamp)">
      <HomepageHeader />
      <main>
        <HomepageFeatures />
        <section className="sre-home-strip" aria-label="SRE Dev Edition Reference">
          <div className="container sre-home-inner">
            <div>
              <Heading as="h2" style={{marginBottom: '0.35rem'}}>
                SRE Dev Edition — Evidence-Backed Learning &amp; Operational Track
              </Heading>
              <p style={{marginBottom: 0}}>
                Preserves 100% of the official Dynamic DevOps Roadmap while adding operational API, Linux/Network RCA,
                AI-era engineering judgment, and dated progress tracking (Baseline: <strong>2026-12-12</strong> · Current Stage: <strong>Module 2</strong>).
              </p>
            </div>
            <div className="sre-home-actions">
              <Link className="button button--primary" to="/sre-dev">
                Open SRE Dev Dashboard
              </Link>
              <Link className="button button--secondary" to="/sre-dev/progress-evidence">
                Progress &amp; Evidence
              </Link>
              <Link className="button button--outline button--secondary" to="/foundations/module-02">
                Active: Module 2
              </Link>
            </div>
          </div>
        </section>
        <HomepageFeaturesModules />
        <HomepageFeaturesText />
      </main>
    </Layout>
  );
}
