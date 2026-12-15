import clsx from 'clsx';
import Link from '@docusaurus/Link';
import Translate, { translate } from '@docusaurus/Translate';
import useBaseUrl from '@docusaurus/useBaseUrl';
import Layout from '@theme/Layout';
import HomepageFeatures from '@site/src/components/HomepageFeatures';
import HomepageFeaturesText from '@site/src/components/HomepageFeaturesText';
import HomepageFeaturesModules from '@site/src/components/HomepageFeaturesModules';
import Heading from '@theme/Heading';
import styles from './index.module.css';

function HomepageHeader() {
  return (
    <header className={clsx('hero hero--primary', styles.heroBanner)}>
      <div className="container">
        <Link
          title={translate({ id: 'homepage.hero.imgTitle', message: 'Roadmap Get Started' })}
          aria-label={translate({ id: 'homepage.hero.imgAria', message: 'Get started page' })}
          href="/getting-started"
        >
          <img
            title={translate({ id: 'homepage.hero.imgAltTitle', message: 'Roadmap Modules' })}
            alt={translate({ id: 'homepage.hero.imgAlt', message: 'Dynamic DevOps Roadmap Modules' })}
            src={useBaseUrl('/img/dynamic-devops-roadmap-modules-homepage.png')}
            width="90%"
          />
        </Link>
        <Heading as="h1" className="hero__title">
          <Translate id="homepage.hero.title">Dynamic DevOps Roadmap</Translate>
        </Heading>
        <p className="hero__subtitle" style={{ fontWeight: '600' }}>
          <Translate id="homepage.hero.tagline">
            Experience-Driven DevOps: Beyond Tools, Where Concepts Meet Real-World Challenges
          </Translate>
        </p>
        <p className="hero__subtitle">
          <Translate id="homepage.hero.description">
            A FREE Pragmatic DevOps learning to kickstart your DevOps career in the Cloud Native era following the Agile MVP style! A DevOps Engineer or Software Engineer, this roadmap is all that you need to start, grow, and expand!
          </Translate>
        </p>
        <div className={clsx(styles.buttons, 'hero-buttons')}>
          <Link
            title={translate({ id: 'homepage.hero.walkthroughTitle', message: 'Roadmap Get Started' })}
            className="button button--secondary button--lg"
            to="/getting-started"
          >
            <Translate id="homepage.hero.walkthroughBtn">⭐ Walkthrough</Translate>
          </Link>
          <Link
            title={translate({ id: 'homepage.hero.quickStartTitle', message: 'Roadmap Quick Start' })}
            className="button button--primary-right button--lg"
            to="/foundations"
          >
            <Translate id="homepage.hero.quickStartBtn">⚡ Quick Start</Translate>
          </Link>
          <Link
            title={translate({ id: 'homepage.hero.faqTitle', message: 'Roadmap FAQ' })}
            className="button button--primary-right button--lg"
            to="/faq"
          >
            <Translate id="homepage.hero.faqBtn">💬 FAQ</Translate>
          </Link>
        </div>
      </div>
    </header>
  );
}

export default function Home(): JSX.Element {
  return (
    <Layout
      title={translate({ id: 'homepage.layout.title', message: 'A FREE Pragmatic DevOps learning' })}
      description={translate({
        id: 'homepage.layout.description',
        message:
          'A FREE pragmatic DevOps learning to kickstart your DevOps career in the Cloud Native era following the Agile MVP style! (also mentorship and bootcamp)',
      })}
    >
      <HomepageHeader />
      <main>
        <HomepageFeatures />
        <section
          className="sre-home-strip"
          aria-label={translate({ id: 'homepage.sreStrip.aria', message: 'SRE Dev Edition Reference' })}
        >
          <div className="container sre-home-inner">
            <div>
              <Heading as="h2" style={{ marginBottom: '0.35rem' }}>
                <Translate id="homepage.sreStrip.title">
                  SRE Dev Edition — Evidence-Backed Learning &amp; Operational Track
                </Translate>
              </Heading>
              <p style={{ marginBottom: 0 }}>
                <Translate
                  id="homepage.sreStrip.body"
                  values={{
                    baselineDate: <strong>2026-12-12</strong>,
                    currentStage: (
                      <strong>
                        <Translate id="homepage.sreStrip.module2">Module 2</Translate>
                      </strong>
                    ),
                  }}
                >
                  {
                    'Preserves 100% of the official Dynamic DevOps Roadmap while adding operational API, Linux/Network RCA, AI-era engineering judgment, and dated progress tracking (Baseline: {baselineDate} · Current Stage: {currentStage}).'
                  }
                </Translate>
              </p>
            </div>
            <div className="sre-home-actions">
              <Link className="button button--primary" to="/sre-dev">
                <Translate id="homepage.sreStrip.dashboardBtn">Open SRE Dev Dashboard</Translate>
              </Link>
              <Link className="button button--secondary" to="/sre-dev/progress-evidence">
                <Translate id="homepage.sreStrip.evidenceBtn">Progress &amp; Evidence</Translate>
              </Link>
              <Link className="button button--outline button--secondary" to="/foundations/module-02">
                <Translate id="homepage.sreStrip.activeBtn">Active: Module 2</Translate>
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
