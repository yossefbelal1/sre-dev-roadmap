import { themes as prismThemes } from 'prism-react-renderer';
import type { Config } from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

const SUBPATH_BASE = '/sre-dev-roadmap/';

function prefixStaticAssetPath(value: string): string {
  const cleanBase = SUBPATH_BASE.replace(/\/+$/, '');
  if (!cleanBase || cleanBase === '/') return value;
  if (
    (value.startsWith('/img/') || value.startsWith('/research/') || value.startsWith('/data/')) &&
    !value.startsWith(`${cleanBase}/`)
  ) {
    return `${cleanBase}${value}`;
  }
  return value;
}

function rehypeSubpathStaticAssets() {
  type AstNode = {
    type?: string;
    attributes?: Array<{ type?: string; name?: string; value?: unknown }>;
    properties?: Record<string, unknown>;
    children?: AstNode[];
  };

  return (tree: AstNode) => {
    const visit = (node: AstNode | undefined) => {
      if (!node || typeof node !== 'object') return;
      if (
        (node.type === 'mdxJsxFlowElement' || node.type === 'mdxJsxTextElement') &&
        Array.isArray(node.attributes)
      ) {
        for (const attr of node.attributes) {
          if (
            attr &&
            attr.type === 'mdxJsxAttribute' &&
            (attr.name === 'src' || attr.name === 'href') &&
            typeof attr.value === 'string'
          ) {
            attr.value = prefixStaticAssetPath(attr.value);
          }
        }
      }
      if (node.type === 'element' && node.properties) {
        if (typeof node.properties.src === 'string') {
          node.properties.src = prefixStaticAssetPath(node.properties.src);
        }
        if (typeof node.properties.href === 'string') {
          node.properties.href = prefixStaticAssetPath(node.properties.href);
        }
      }
      if (Array.isArray(node.children)) {
        for (const child of node.children) {
          visit(child);
        }
      }
    };
    visit(tree);
  };
}

const config: Config = {
  title: 'Dynamic DevOps Roadmap',
  tagline: 'Experience-Driven DevOps: Beyond Tools, Where Concepts Meet Real-World Challenges',
  favicon: 'img/favicon.ico',

  // Set the production url of your site here
  url: 'https://yossefbelal1.github.io',
  // Set the /<baseUrl>/ pathname under which your site is served
  // For GitHub pages deployment, it is often '/<projectName>/'
  baseUrl: SUBPATH_BASE,

  // GitHub pages deployment config.
  // If you aren't using GitHub pages, you don't need these.
  organizationName: 'yossefbelal1',
  projectName: 'sre-dev-roadmap',
  trailingSlash: true,

  onBrokenLinks: 'throw',
  // @docusaurus/core@3.9.2 defaults markdown.hooks.onBrokenMarkdownLinks to 'warn',
  // whereas @docusaurus/types is still pinned at 3.5.2 (pre-hooks) and top-level
  // onBrokenMarkdownLinks emits a v4 deprecation warning in 3.9.2 runtime.
  // Restore markdown.hooks once @docusaurus/types is upgraded to ^3.9.2.

  // Even if you don't use internationalization, you can use this field to set
  // useful metadata like html lang. For example, if your site is Chinese, you
  // may want to replace "en" with "zh-Hans".
  i18n: {
    defaultLocale: 'en',
    locales: ['en', 'ar'],
    localeConfigs: {
      en: {
        label: 'English',
        direction: 'ltr',
        htmlLang: 'en',
      },
      ar: {
        label: 'العربية',
        direction: 'rtl',
        htmlLang: 'ar',
      },
    },
  },

  customFields: {
    description: 'A FREE Pragmatic DevOps learning to kickstart your DevOps career in the Cloud Native era following the Agile MVP style! A DevOps Engineer or Software Engineer, this roadmap is all that you need to start, grow, and expand!',
  },

  presets: [
    [
      'classic',
      {
        docs: {
          routeBasePath: '/',
          sidebarPath: './sidebars.ts',
          rehypePlugins: [rehypeSubpathStaticAssets],
          // Please change this to your repo.
          // Remove this to remove the "edit this page" links.
          editUrl: 'https://github.com/yossefbelal1/sre-dev-roadmap/tree/main',
        },
        blog: false,
        theme: {
          customCss: './src/css/custom.css',
        },
      } satisfies Preset.Options,
    ],
  ],

  plugins: [
    require.resolve("docusaurus-plugin-image-zoom"),
    [
      '@docusaurus/plugin-google-gtag',
      {
        trackingID: 'G-TZPYKXVZTV',
      },
    ],
  ],

  themes: [
    // ... Your other themes.
    [
      require.resolve("@easyops-cn/docusaurus-search-local"),
      /** @type {import("@easyops-cn/docusaurus-search-local").PluginOptions} */
      ({
        hashed: true,
        indexBlog: false,
        indexDocs: true,
        docsRouteBasePath: "/",
        searchBarPosition: "right",
        language: ["en", "ar"],
        highlightSearchTermsOnTargetPage: true,
        explicitSearchResultPath: true,
      }),
    ],
  ],

  headTags: [
    // Declare Apple touch icon.
    {
      tagName: 'link',
      attributes: {
        rel: "apple-touch-icon",
        type: "image/png",
        sizes: "300x300",
        href: "/sre-dev-roadmap/img/apple-touch-icon.png",
      },
    },
    // Declare JSON-LD structured data.
    {
      tagName: 'script',
      attributes: {
        type: 'application/ld+json',
      },
      innerHTML: JSON.stringify({
        '@context': 'https://schema.org',
        '@type': 'EducationalOccupationalProgram',
        educationalProgramMode: 'blended',
        name: 'Dynamic DevOps Roadmap — SRE Dev Edition',
        url: 'https://yossefbelal1.github.io/sre-dev-roadmap/',
        logo: 'https://yossefbelal1.github.io/sre-dev-roadmap/img/logo.svg',
      }),
    },
  ],

  themeConfig: {
    colorMode: {
      defaultMode: 'dark',
      disableSwitch: false,
      respectPrefersColorScheme: false,
    },
    metadata: [
      { name: 'keywords', content: 'devops roadmap, devops, roadmap, career, career shift, sre, cloud, platform, software' },
      { name: 'twitter:card', content: 'summary_large_image' },
      { name: 'twitter:title', content: 'A FREE Pragmatic Roadmap | Dynamic DevOps Roadmap' },
      { name: 'twitter:description', content: 'A FREE Pragmatic DevOps learning to kickstart your DevOps career in the Cloud Native era following the Agile MVP style! (also mentorship and bootcamp)' },
    ],
    announcementBar: {
      id: 'announcement',
      content: '<strong>Community Post Picks:</strong> <a target="_blank" href="https://newsletter.devopsroadmap.io/p/stop-babysitting-your-team-let-your-team-evolve">Stop Babysitting Your Team: Let your team evolve! ↗️</a>',
      backgroundColor: '#303846',
      textColor: '#ffffff',
      isCloseable: false,
    },
    image: 'img/dynamic-devops-roadmap-modules.png',
    docs: {
      sidebar: {
        autoCollapseCategories: false,
      },
    },
    navbar: {
      title: 'Dynamic DevOps Roadmap',
      logo: {
        alt: 'Dynamic DevOps Roadmap Logo',
        src: 'img/logo.svg',
      },
      items: [
        {
          docId: "getting-started/README",
          label: 'Getting Started',
          position: "left",
          type: "doc",
        },
        {
          docId: "foundations/README",
          label: "Foundations",
          position: "left",
          type: "doc",
        },
        {
          docId: "projects/README",
          label: 'Projects',
          position: "left",
          type: "doc",
        },
        {
          docId: "interview/README",
          label: 'Interview',
          position: "left",
          type: "doc",
        },
        {
          label: 'SRE Dev',
          position: 'left',
          items: [
            {
              docId: 'sre-dev/README',
              label: 'Overview (SRE Dev)',
              type: 'doc',
            },
            {
              docId: 'sre-dev/learning-progress/README',
              label: 'Learning Progress',
              type: 'doc',
            },
            {
              docId: 'sre-dev/hivebox/README',
              label: 'HiveBox Tracker',
              type: 'doc',
            },
            {
              docId: 'sre-dev/career-readiness/README',
              label: 'Career Readiness',
              type: 'doc',
            },
            {
              docId: 'sre-dev/next-actions/README',
              label: 'Next Actions',
              type: 'doc',
            },
            {
              docId: 'sre-dev/deployment-automation/README',
              label: 'Deployment & ChatGPT',
              type: 'doc',
            },
            {
              docId: 'sre-dev/progress-evidence/README',
              label: 'Progress & Evidence Ledger',
              type: 'doc',
            },
            {
              docId: 'sre-dev/engineering-standards/README',
              label: 'Engineering Standards',
              type: 'doc',
            },
            {
              docId: 'sre-dev/platform-and-sre/README',
              label: 'Platform & SRE Map',
              type: 'doc',
            },
            {
              docId: 'sre-dev/ai-engineering/README',
              label: 'AI-Era Engineering',
              type: 'doc',
            },
            {
              docId: 'sre-dev/cloud-security-finops/README',
              label: 'Cloud Security & FinOps',
              type: 'doc',
            },
            {
              docId: 'sre-dev/ai-infrastructure/README',
              label: 'AI Infra (Post-M7)',
              type: 'doc',
            },
          ],
        },
        {
          label: 'More',
          position: "left",
          items: [
            {
              docId: "general/faq/README",
              label: 'FAQ',
              type: "doc",
            },
            {
              docId: "general/learning-plan/README",
              label: 'Learning Plan',
              type: "doc",
            },
            {
              docId: "growth/README",
              label: 'Growth',
              type: "doc",
            },
          ]
        },
        {
          label: '⭐ Star on GitHub (2.5k+)',
          href: 'https://github.com/DevOpsHiveHQ/dynamic-devops-roadmap',
          position: 'right',
        },
        {
          label: '✉️ Community',
          href: 'https://newsletter.devopsroadmap.io/subscribe',
          position: 'right',
        },
        {
          label: 'Telegram',
          href: 'https://t.me/DevOpsHive/985',
          position: 'right',
        },
        {
          type: 'localeDropdown',
          position: 'right',
        },
      ],
    },
    footer: {
      style: 'dark',
      links: [
        {
          title: 'Roadmap',
          items: [
            {
              label: 'FAQ',
              to: '/faq',
            },
            {
              label: 'Getting Started',
              to: '/getting-started',
            },
            {
              label: 'Foundations',
              to: '/foundations',
            },
          ],
        },
        {
          title: 'Next Steps',
          items: [
            {
              label: 'Hands-on Projects',
              to: '/projects',
            },
            {
              label: 'Interview Preparation',
              to: '/interview',
            },
            {
              label: 'Career Growth',
              to: '/growth',
            },
          ],
        },
        {
          title: 'Project Links',
          items: [
            {
              label: 'GitHub',
              href: 'https://github.com/DevOpsHiveHQ/dynamic-devops-roadmap',
            },
            {
              label: 'Community',
              href: 'https://newsletter.devopsroadmap.io/subscribe',
            },
            {
              label: 'Telegram',
              href: 'https://t.me/DevOpsHive/985',
            },
          ],
        },
      ],
      copyright: `Dynamic DevOps Roadmap by <a target="_blank" href="https://devopshive.com/">DevOps Hive</a> and under the open-source license <a target="_blank" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> © ${new Date().getFullYear()}`,
    },
    prism: {
      theme: prismThemes.github,
      darkTheme: prismThemes.dracula,
    },
    zoom: {
      selector: '.markdown :not(em) > img',
      config: {
        background: {
          light: 'rgb(255, 255, 255)',
          dark: 'rgb(50, 50, 50)'
        }
      }
    }
  } satisfies Preset.ThemeConfig,
};

export default config;
