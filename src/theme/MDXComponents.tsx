import React from 'react';
import MDXComponents from '@theme-original/MDXComponents';
import useBaseUrl from '@docusaurus/useBaseUrl';

function MdxBaseUrlImg(props: React.ComponentProps<'img'>): React.JSX.Element {
  const src = typeof props.src === 'string' ? props.src : '';
  const withBase = useBaseUrl(src);
  const resolvedSrc = src.startsWith('/img/') ? withBase : props.src;
  const OriginalImg = MDXComponents.img as React.ComponentType<React.ComponentProps<'img'>> | undefined;
  if (OriginalImg) {
    return <OriginalImg {...props} src={resolvedSrc} />;
  }
  return <img {...props} src={resolvedSrc} />;
}

function MdxBaseUrlAnchor(props: React.ComponentProps<'a'>): React.JSX.Element {
  const href = typeof props.href === 'string' ? props.href : '';
  const withBase = useBaseUrl(href);
  if (href.startsWith('/img/') || href.startsWith('/research/')) {
    return <a {...props} href={withBase} />;
  }
  const OriginalA = MDXComponents.a as React.ComponentType<React.ComponentProps<'a'>> | undefined;
  if (OriginalA) {
    return <OriginalA {...props} />;
  }
  return <a {...props} />;
}

export default {
  ...MDXComponents,
  img: MdxBaseUrlImg,
  a: MdxBaseUrlAnchor,
};
