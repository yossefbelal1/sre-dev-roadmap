import React from 'react';
import Content from '@theme-original/DocItem/Content';
import type ContentType from '@theme/DocItem/Content';
import type { WrapperProps } from '@docusaurus/types';
import { useLocation } from '@docusaurus/router';
import { HiveBoxSreExtension } from '@site/src/components/SreDev/HiveBoxSreExtension';

type Props = WrapperProps<typeof ContentType>;

export default function ContentWrapper(props: Props): JSX.Element {
  const { pathname } = useLocation();
  const normalizedPath = pathname.replace(/\/+$/, '');
  const isHiveBoxPage =
    normalizedPath === '/projects/hivebox' || normalizedPath.endsWith('/projects/hivebox');

  return (
    <>
      <Content {...props} />
      {isHiveBoxPage && <HiveBoxSreExtension />}
    </>
  );
}
