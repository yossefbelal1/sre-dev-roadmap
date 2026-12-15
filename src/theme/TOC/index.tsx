import TOC from '@theme-original/TOC';
import type TOCType from '@theme/TOC';
import Link from '@docusaurus/Link';
import Translate, { translate } from '@docusaurus/Translate';
import type { WrapperProps } from '@docusaurus/types';

function SidebarButton() {
  const divStyle = {
    paddingTop: 32,
  };

  const linkStyle = {
    whiteSpace: 'normal',
    margin: '0.5rem 0',
  };

  return (
    <div style={divStyle}>
      <Link
        style={linkStyle}
        title={translate({ id: 'toc.joinCommunityTitle', message: 'Join the Community' })}
        rel="noopener noreferrer"
        className="button button--secondary button--lm"
        to="https://newsletter.devopsroadmap.io/subscribe"
      >
        <Translate id="toc.joinCommunityBtn">Join the Community →</Translate>
      </Link>
      <Link
        style={linkStyle}
        title={translate({ id: 'toc.starGithubTitle', message: 'Star on GitHub' })}
        rel="noopener noreferrer"
        className="button button--secondary button--lm"
        to="https://github.com/DevOpsHiveHQ/dynamic-devops-roadmap"
      >
        <Translate id="toc.starGithubBtn">Star on GitHub →</Translate>
      </Link>
    </div>
  );
}

type Props = WrapperProps<typeof TOCType>;

export default function TOCWrapper(props: Props): JSX.Element {
  return (
    <div style={{ position: 'sticky', top: 76 }}>
      <TOC {...props} />
      <SidebarButton />
    </div>
  );
}
