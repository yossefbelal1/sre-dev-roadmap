import Heading from '@theme/Heading';
import styles from './styles.module.css';
import Link from '@docusaurus/Link';
import Translate, { translate } from '@docusaurus/Translate';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

type FeatureItem = {
  link: string;
  dataPrefix: string;
  prefix: string;
  title: string;
  icon: string;
  description: JSX.Element;
  focusAreas: string;
};

type FocusAreasData = {
  data: string;
};

function getFeatureList(isAr: boolean): FeatureItem[] {
  if (isAr) {
    return [
      {
        dataPrefix: 'Kickoff',
        prefix: 'البداية',
        title: 'نقطة الانطلاق',
        icon: '⭐',
        link: '/getting-started',
        description: (
          <>
            نقطة دخولك إلى خارطة DevOps الديناميكية! تغطي مواضيع ما قبل البداية وخطة التعلم وأنماط الخارطة المختلفة والأساسيات وفهرس الخارطة.
          </>
        ),
        focusAreas: '',
      },
      {
        dataPrefix: 'Learning',
        prefix: 'التعلم',
        title: 'الأساسيات',
        icon: '🏛️',
        link: '/foundations',
        description: (
          <>
            ابنِ أساساً متيناً لمسارك المهني في DevOps بأسلوب تدريجي وتكراري.
            <ul className={styles.inlineList}>
              <li><Link to="/foundations/introduction">المقدمة</Link></li>
              <li><Link to="/foundations/module-01">الوحدة 1: مرحباً بك في عالم DevOps</Link></li>
              <li><Link to="/foundations/module-02">الوحدة 2: الأساسيات — جوهر DevOps</Link></li>
              <li><Link to="/foundations/module-03">الوحدة 3: البداية — وضع الأساس</Link></li>
              <li><Link to="/foundations/module-04">الوحدة 4: التوسع — بناء الهيكل</Link></li>
              <li><Link to="/foundations/module-05">الوحدة 5: التحول — إتمام البنية</Link></li>
              <li><Link to="/foundations/module-06">الوحدة 6: التحسين — الاستمرار في التطوير</Link></li>
              <li><Link to="/foundations/module-07">الوحدة 7: مشروع التخرج</Link></li>
              <li><Link to="/foundations/next-steps">الخطوات التالية</Link></li>
            </ul>
          </>
        ),
        focusAreas: '',
      },
      {
        dataPrefix: 'Foundations',
        prefix: 'الأساسيات',
        title: 'المقدمة',
        icon: '📖',
        link: '/foundations/introduction',
        description: (
          <>
            نظرة شاملة على خارطة DevOps الديناميكية وكيف يختلف هذا المسار المبني على أسلوب MVP عن الخرائط الخطية التقليدية.
          </>
        ),
        focusAreas: 'استراتيجية التعلم • مجالات التركيز • طوبولوجيا DevOps • المهارات الشخصية',
      },
      {
        dataPrefix: 'Foundations',
        prefix: 'الأساسيات',
        title: 'الوحدة 1: مرحباً بك في عالم DevOps',
        icon: '🌱',
        link: '/foundations/module-01',
        description: (
          <>
            مقدمة في نموذج DevOps ومجالات التركيز، والعلاقة بين DevOps وDevSecOps وAgile ضمن دورة حياة تطوير البرمجيات SDLC، مع المرحلة الأولى من مشروع HiveBox.
          </>
        ),
        focusAreas: 'تقديم • إنتاج البرمجيات • منهجية DevOps',
      },
      {
        dataPrefix: 'Foundations',
        prefix: 'الأساسيات',
        title: 'الوحدة 2: الأساسيات — جوهر DevOps',
        icon: '⚙️',
        link: '/foundations/module-02',
        description: (
          <>
            تعلّم أساسيات Python وأدوات التطوير الشائعة وGit، ثم أساسيات Linux والأدوات وبرمجة Bash وأساسيات Docker والحاويات — وأخيراً التطبيق العملي في HiveBox المرحلة 2.
          </>
        ),
        focusAreas: 'البرمجة • نظام التشغيل • الحاويات',
      },
      {
        dataPrefix: 'Foundations',
        prefix: 'الأساسيات',
        title: 'الوحدة 3: البداية — وضع الأساس',
        icon: '🏗️',
        link: '/foundations/module-03',
        description: (
          <>
            حدّد الأهداف وأولويات المتطلبات وتعمق في نمطية الكود والاختبارات وضمان الجودة، ثم أفضل ممارسات Docker وبوابات الجودة في CI عبر GitHub Actions — مع HiveBox المرحلة 3.
          </>
        ),
        focusAreas: 'التخطيط • البرمجة • الحاويات • التكامل المستمر',
      },
      {
        dataPrefix: 'Foundations',
        prefix: 'الأساسيات',
        title: 'الوحدة 4: التوسع — بناء الهيكل',
        icon: '🧱',
        link: '/foundations/module-04',
        description: (
          <>
            راجع الأهداف وطبق منهجية Twelve-Factor App وأفضل ممارسات REST API وKubernetes لتنسيق الحاويات والمراقبة والتسليم المستمر والسحابة — مع HiveBox المرحلة 4.
          </>
        ),
        focusAreas: 'التخطيط • البرمجة • الحاويات • المراقبة • CI • التسليم المستمر • البنية التحتية',
      },
      {
        dataPrefix: 'Foundations',
        prefix: 'الأساسيات',
        title: 'الوحدة 5: التحول — إتمام البنية',
        icon: '🔧',
        link: '/foundations/module-05',
        description: (
          <>
            نقّح الأهداف وكامل الكود مع الأنظمة الخارجية واختبارات التكامل، واستخدم البنية ككود Terraform وإدارة تهيئة Kubernetes عبر Helm وKustomize — مع HiveBox المرحلة 5.
          </>
        ),
        focusAreas: 'التخطيط • البرمجة • البنية التحتية • الحاويات • المراقبة • التسليم المستمر',
      },
      {
        dataPrefix: 'Foundations',
        prefix: 'الأساسيات',
        title: 'الوحدة 6: التحسين — الاستمرار في التطوير',
        icon: '🚀',
        link: '/foundations/module-06',
        description: (
          <>
            أجرِ مراجعات Agile وحسّن أداء الكود وأمّن سلسلة التوريد البرمجية، وابنِ بنية متعددة البيئات مع تجميع السجلات وأتمتة الإصدارات وGitOps مع Argo CD — مع HiveBox المرحلة 6.
          </>
        ),
        focusAreas: 'التخطيط • البرمجة • البنية التحتية • الحاويات • CI • CD • النشر المستمر',
      },
      {
        dataPrefix: 'Foundations',
        prefix: 'الأساسيات',
        title: 'الوحدة 7: مشروع التخرج',
        icon: '🎓',
        link: '/foundations/module-07',
        description: (
          <>
            مشروع ذاتي التوجيه يجمع كل ما تعلمته لبناء مشروع بمستوى صناعي يشمل تحديد المتطلبات ووضع الخطة والتنفيذ ثم المراجعة والتحسين.
          </>
        ),
        focusAreas: 'المتطلبات • التخطيط • التنفيذ • المراجعة',
      },
      {
        dataPrefix: 'Foundations',
        prefix: 'الأساسيات',
        title: 'الخطوات التالية',
        icon: '🎯',
        link: '/foundations/next-steps',
        description: (
          <>
            حان وقت مواجهة سوق العمل والتحضير للخطوة القادمة: إعداد السيرة الذاتية وخطاب التغطية، رسم خريطة المهارات الرادارية، ومناقشة الشهادات والخطوات المهنية اللاحقة.
          </>
        ),
        focusAreas: '',
      },
      {
        dataPrefix: 'Practicing',
        prefix: 'الممارسة',
        title: 'مشاريع عملية إضافية',
        icon: '🛠️',
        link: '/projects',
        description: (
          <>
            كان HiveBox مشروعاً عملياً رائعاً! ماذا عن المزيد؟ استكشف مشاريع شاملة لأفضل ممارسات Docker وأتمتة الإصدار والنشر وتجهيز البيئات المتعددة.
          </>
        ),
        focusAreas: '',
      },
      {
        dataPrefix: 'Job Finding',
        prefix: 'التوظيف',
        title: 'التحضير للمقابلات',
        icon: '💼',
        link: '/interview',
        description: (
          <>
            كيف تستعد لمقابلة DevOps؟ أياً كان دورك أو مستواك الوظيفي، ستجد هنا أسئلة المقابلات الشائعة والسيناريوهات وأفضل الممارسات.
          </>
        ),
        focusAreas: '',
      },
      {
        dataPrefix: 'Advanced',
        prefix: 'متقدم',
        title: 'النمو المهني',
        icon: '📈',
        link: '/growth',
        description: (
          <>
            مبارك! أصبحت مهندس DevOps الآن — ما المسارات المتقدمة التالية؟ استكشف فرص التوسع في المجالات التخصصية:
            <ul className={styles.inlineList}>
              <li><Link to="/growth/devops">DevOps</Link></li>
              <li><Link to="/growth/devsecops">DevSecOps</Link></li>
              <li><Link to="/growth/cloud">هندسة السحابة</Link></li>
              <li><Link to="/growth/sre">هندسة موثوقية المواقع (SRE)</Link></li>
              <li><Link to="/growth/platform">هندسة المنصات</Link></li>
              <li><Link to="/growth/dataops">DataOps</Link></li>
              <li><Link to="/growth/mlops">MLOps</Link></li>
              <li><Link to="/growth/aiops">AIOps</Link></li>
            </ul>
          </>
        ),
        focusAreas: '',
      },
      {
        dataPrefix: 'FAQ',
        prefix: 'الأسئلة',
        title: 'الأسئلة الشائعة',
        icon: 'ℹ️',
        link: '/faq',
        description: (
          <>
            أكثر الأسئلة تكراراً حول خارطة DevOps الديناميكية. يُنصح بشدة بقراءة هذه الصفحة قبل البدء في الخارطة.
          </>
        ),
        focusAreas: '',
      },
    ];
  }

  return [
    {
      dataPrefix: 'Kickoff',
      prefix: 'Kickoff',
      title: 'Getting Started',
      icon: '⭐',
      link: '/getting-started',
      description: (
        <>
          Your entrypoint for the Dynamic DevOps Roadmap! It covers topics like before you start, learning plan,
          the different modes of the roadmap, foundations, and the roadmap index.
        </>
      ),
      focusAreas: '',
    },
    {
      dataPrefix: 'Learning',
      prefix: 'Learning',
      title: 'Foundations',
      icon: '🏛️',
      link: '/foundations',
      description: (
        <>
          Build a strong foundations for your DevOps career in an iterative and progressive manner.
          <ul className={styles.inlineList}>
            <li><Link to="/foundations/introduction">Introduction</Link></li>
            <li><Link to="/foundations/module-01">Module 1: Welcome to the DevOps World</Link></li>
            <li><Link to="/foundations/module-02">Module 2: Basics - DevOps Core</Link></li>
            <li><Link to="/foundations/module-03">Module 3: Start - Laying the Base</Link></li>
            <li><Link to="/foundations/module-04">Module 4: Expand - Constructing a Shell</Link></li>
            <li><Link to="/foundations/module-05">Module 5: Transform - Finishing the Structure</Link></li>
            <li><Link to="/foundations/module-06">Module 6: Optimize - Keep Improving</Link></li>
            <li><Link to="/foundations/module-07">Module 7: Capstone Project</Link></li>
            <li><Link to="/foundations/next-steps">Next Steps</Link></li>
          </ul>
        </>
      ),
      focusAreas: '',
    },
    {
      dataPrefix: 'Foundations',
      prefix: 'Foundations',
      title: 'Introduction',
      icon: '📖',
      link: '/foundations/introduction',
      description: (
        <>
          An overview of our Dynamic DevOps Roadmap and how this MVP-style roadmap differs from other
          linear roadmaps.
        </>
      ),
      focusAreas: 'Learning Strategy • Focus Areas • DevOps Topology • Soft Skills',
    },
    {
      dataPrefix: 'Foundations',
      prefix: 'Foundations',
      title: 'Module 1: Welcome to the DevOps World',
      icon: '🌱',
      link: '/foundations/module-01',
      description: (
        <>
          An introduction to the DevOps paradigm and the focus areas. Also, the relationship between
          DevOps, DevSecOps, and Agile in light of the Software Development Life Cycle (SDLC), in the end,
          is the initial part of the HiveBox project, phase 1.
        </>
      ),
      focusAreas: 'Foreword • Software Production • DevOps Methodology',
    },
    {
      dataPrefix: 'Foundations',
      prefix: 'Foundations',
      title: 'Module 2: Basics - DevOps Core',
      icon: '⚙️',
      link: '/foundations/module-02',
      description: (
        <>
          Learn Python fundamentals, common development tools, and Git basics. Then, gain Linux
          essentials, common tools, and bash scripting skills. Also, cover Docker and containers fundamentals
          — finally, a hands-on with the HiveBox project phase 2.
        </>
      ),
      focusAreas: 'Code • Operating System • Containers',
    },
    {
      dataPrefix: 'Foundations',
      prefix: 'Foundations',
      title: 'Module 3: Start - Laying the Foundation',
      icon: '🏗️',
      link: '/foundations/module-03',
      description: (
        <>
          Define goals, prioritize requirements, dive into code modularity, and then move to testing and
          quality assurance. Implement unit tests, follow Docker best practices, and explore quality gates
          in continuous integration with GitHub Actions — finally, a hands-on with the HiveBox project phase 3.
        </>
      ),
      focusAreas: 'Planning • Code • Containers • Continuous Integration',
    },
    {
      dataPrefix: 'Foundations',
      prefix: 'Foundations',
      title: 'Module 4: Expand - Constructing a Shell',
      icon: '🧱',
      link: '/foundations/module-04',
      description: (
        <>
          Review goals in planning, then apply the Twelve-Factor App methodology and REST API best
          practices. Embrace Kubernetes for container orchestration. Then explore observability, dive into
          continuous delivery solutions, also an overview of Cloud Computing — and finally, a hands-on
          with the HiveBox project phase 4.
        </>
      ),
      focusAreas: 'Planning • Code • Containers • Observability • Continuous Integration • Continuous Delivery • Infrastructure',
    },
    {
      dataPrefix: 'Foundations',
      prefix: 'Foundations',
      title: 'Module 5: Transform - Finishing the Structure',
      icon: '🔧',
      link: '/foundations/module-05',
      description: (
        <>
          Refine goals, integrate code with external systems, and write integration tests. Also, utilize
          Infrastructure as Code, learn Terraform essentials, and Kubernetes configuration management like
          Helm and Kustomize. Then, implement CD best practices — and finally, a hands-on with the HiveBox
          project phase 5.
        </>
      ),
      focusAreas: 'Planning • Code • Infrastructure • Containers • Observability • Continuous Delivery',
    },
    {
      dataPrefix: 'Foundations',
      prefix: 'Foundations',
      title: 'Module 6: Keep Improving',
      icon: '🚀',
      link: '/foundations/module-06',
      description: (
        <>
          Conduct Agile retrospectives to analyze the improvement areas, optimize code performance, and
          secure the software supply chain. Then, implement a multi-environment architecture with a log
          aggregation system for observability. Also, set up end-to-end release automation, explored
          continuous deployment with GitOps and Argo CD — and finally, a hands-on with the HiveBox
          project phase 6.
        </>
      ),
      focusAreas: 'Planning • Code • Infrastructure • Containers • Continuous Integration • Continuous Delivery • Continuous Deployment',
    },
    {
      dataPrefix: 'Foundations',
      prefix: 'Foundations',
      title: 'Module 7: Capstone Project',
      icon: '🎓',
      link: '/foundations/module-07',
      description: (
        <>
          Self-driven project to put everything together and create an industry-grade project which
          includes defining the requirements, setting the plan, implementation, then reviewing and
          refinement.
        </>
      ),
      focusAreas: 'Requirements • Planning • Implementation • Review',
    },
    {
      dataPrefix: 'Foundations',
      prefix: 'Foundations',
      title: 'Next Steps',
      icon: '🎯',
      link: '/foundations/next-steps',
      description: (
        <>
          Now, it's time to face the real world and prepare for the next step. Together, we will craft
          your CV and cover letter. Then, create a skills radar chart to know your strengths and areas and
          what you need to develop more. Also, discuss DevOps certificates and explore the following steps
          as a DevOps engineer.
        </>
      ),
      focusAreas: '',
    },
    {
      dataPrefix: 'Practicing',
      prefix: 'Practicing',
      title: 'More Hands-on Projects',
      icon: '🛠️',
      link: '/projects',
      description: (
        <>
          The HiveBox was a great hands-on project! What about more? Find out more end-to-end and use-case hands-on projects.
          Docker Best Practices, Release Automation, Deployment Automation, Multi-Environment Setup, and more.
        </>
      ),
      focusAreas: '',
    },
    {
      dataPrefix: 'Job Finding',
      prefix: 'Job Finding',
      title: 'Interview Preparation',
      icon: '💼',
      link: '/interview',
      description: (
        <>
          How to prepare for the DevOps interview? It doesn't matter what your role is (DevOps Engineer or Software Engineer),
          what your level is (Junior, Medior, or Senior), here are interview questions and best practices.
        </>
      ),
      focusAreas: '',
    },
    {
      dataPrefix: 'Advanced',
      prefix: 'Advanced',
      title: 'Career Growth',
      icon: '📈',
      link: '/growth',
      description: (
        <>
          Congratulations! You're now a DevOps Engineer; what are other advanced or promising career paths?
          Let's cover growth opportunities in different areas.
          <ul className={styles.inlineList}>
            <li><Link to="/growth/devops">DevOps</Link></li>
            <li><Link to="/growth/devsecops">DevSecOps</Link></li>
            <li><Link to="/growth/cloud">Cloud Engineering</Link></li>
            <li><Link to="/growth/sre">Site Reliability Engineering (SRE)</Link></li>
            <li><Link to="/growth/platform">Platform Engineering</Link></li>
            <li><Link to="/growth/dataops">DataOps</Link></li>
            <li><Link to="/growth/mlops">MLOps</Link></li>
            <li><Link to="/growth/aiops">AIOps</Link></li>
          </ul>
        </>
      ),
      focusAreas: '',
    },
    {
      dataPrefix: 'FAQ',
      prefix: 'FAQ',
      title: 'Frequently Asked Questions',
      icon: 'ℹ️',
      link: '/faq',
      description: (
        <>
          The most frequently asked questions about the Dynamic DevOps Roadmap.
          It's highly recommended that you read this page before starting with the roadmap.
        </>
      ),
      focusAreas: '',
    },
  ];
}

function FocusAreas({ data }: FocusAreasData) {
  if (data) {
    return (
      <>
        <span className="timeline-focus-areas">
          <Translate id="homepage.modules.focusAreasLabel">Focus areas:</Translate>
        </span>{' '}
        {data}
      </>
    );
  }
  return '';
}

function Feature({ dataPrefix, prefix, title, icon, link, description, focusAreas }: FeatureItem) {
  return (
    <li className="event" data-prefix={dataPrefix} data-label={prefix} data-icon={icon}>
      <h3><Link to={link}>{title}</Link></h3>
      <div className="margin-bottom--md">{description}</div>
      <FocusAreas data={focusAreas} />
    </li>
  );
}

export function HomepageFeaturesModulesOnly(): JSX.Element {
  const { i18n } = useDocusaurusContext();
  const list = getFeatureList(i18n.currentLocale === 'ar');
  return (
    <section id="career-roadmap" className="section timeline-outer">
      <div className="container" id="timeline-content">
        <div className="row">
          <ul className="timeline">
            {list.map((props, idx) => (
              <Feature key={idx} {...props} />
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

export default function HomepageFeaturesModules(): JSX.Element {
  return (
    <>
      <Heading as="h2" className={styles.featuresHeader} id="walkthrough">
        <Translate id="homepage.modules.walkthroughHeader">Dynamic DevOps Roadmap Walkthrough</Translate>
      </Heading>
      <div className={styles.walkthrough}>
        <HomepageFeaturesModulesOnly />
      </div>
      <div className="featuresButton">
        <Link
          title={translate({ id: 'homepage.modules.startNowTitle', message: 'Roadmap Modules' })}
          className="button button--secondary button--lg"
          to="/getting-started"
        >
          <Translate id="homepage.modules.startNowBtn">Start Now →</Translate>
        </Link>
      </div>
    </>
  );
}
