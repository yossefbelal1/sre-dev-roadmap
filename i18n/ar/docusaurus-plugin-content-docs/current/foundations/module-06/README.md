---
title: "الوحدة 6: التحسين — الاستمرار في التطوير"
sidebar_label: "6. التحسين — الاستمرار في التطوير"
description: "إجراء مراجعات Agile الاسترجاعية، تحسين أداء الكود، تأمين سلسلة التوريد البرمجية، معمارية البيئات المتعددة، مشغلات Kubernetes، أتمتة الإصدار، والنشر المستمر عبر GitOps وArgo CD — مع HiveBox المرحلة 6."
image: /img/reconciliation-loop.png
toc_max_heading_level: 2
tags:
  - Agile
  - Code
  - Containers
  - Continuous Delivery
  - Continuous Deployment
  - Continuous Integration
  - GitOps
  - Infrastructure
  - Kubernetes
  - Observability
  - Planning
  - Supply Chain Security
keywords:
  - Agile
  - Code
  - Containers
  - Continuous Delivery
  - Continuous Deployment
  - Continuous Integration
  - GitOps
  - Infrastructure
  - Kubernetes
  - Observability
  - Planning
  - Supply Chain Security
---

import ModuleHeader from '@site/src/components/ModuleHeader';
import {DevOpsRoleTopics, TargetAudience} from '@site/src/components/Audience';
import Quiz from '@site/src/components/Quiz';
import QuizData from '@site/docs/foundations/module-06/module-06-quiz.json';
import {DepthBadge, SourceBadge, StatusBadge, TrackBadge} from '@site/src/components/SreDev/Badges';
import {
  ModuleGateSection,
  ModuleOverviewPanel,
  SectionAccordion,
  SupportingActivitiesDrawer,
} from '@site/src/components/Roadmap/ModuleExperience';

<ModuleHeader />

<p align="center">
  <img class="module-overview-image" alt="نظرة عامة على الوحدة" border="0" width="90%"
    src={require('@site/docs/foundations/module-06/module-06-overview.png').default} />
</p>

## نظرة عامة على الوحدة {#module-overview}

<ModuleOverviewPanel
  moduleNum={6}
  focusAreasText="التخطيط، البرمجة، البنية التحتية، الحاويات، CI، CD وGitOps"
  objectives={["إدارة المراجعات الاسترجاعية لـ Agile، وتحسين الأداء، وتحصين أمن سلسلة التوريد البرمجية.", "تطبيق معمارية البيئات المتعددة، مشغلات Kubernetes Operators، أتمتة الإصدار، وArgo CD GitOps.", "تسليم موثوقية وتسليم بمستوى الإنتاج لمشروع HiveBox المرحلة 6."]}
/>

<SectionAccordion sectionId="sec-6-1" anchorId="61-planning---agile-retrospective" title="6.1 التخطيط — المراجعة الاسترجاعية لـ Agile" defaultOpen={false}>

## 6.1 التخطيط — المراجعة الاسترجاعية لـ Agile {#61-planning---agile-retrospective}

<img class="img-right" align="right" width="25%" src="/img/topics/planning.png"></img>

### الجمهور {#61-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#61-what-you-need-to-know}

- المراجعة الاسترجاعية (`Retrospective`) مساحة آمنة بدون لوم (blameless) تركز على تحسين الأنظمة والعمليات لا لوم الأفراد، وتعتمد على البيانات والأرقام وتنتهي بمخرجات عملية قابلة للتنفيذ.

### المصادر {#61-resources}

- [Sprint Retrospective: How to Hold an Effective Meeting - Atlassian](https://www.atlassian.com/team-playbook/plays/retrospective)

</SectionAccordion>

<SectionAccordion sectionId="sec-6-2" anchorId="62-code---performance-optimization" title="6.2 البرمجة — تحسين الأداء" defaultOpen={false}>

## 6.2 البرمجة — تحسين الأداء {#62-code---performance-optimization}

<img class="img-right" align="right" width="25%" src="/img/topics/code.png"></img>

### الجمهور {#62-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#62-what-you-need-to-know}

- تجنب `التحسين المبكر (premature optimization)`؛ واستخدم التخزين المؤقت (`caching`) مثل Valkey/Memcached وCDN، وقلل استدعاءات الـ API الخارجية، وأخرج العمليات الثابتة خارج الحلقات، واستعن بأدوات التحليل (`profiling`) عند الحاجة الفعلية.

### المصادر {#62-resources}

- [Optimizing Performance: Tips for Speeding Up Your Applications - SkillReactor](https://www.skillreactor.io/blog/optimizing-performance-tips-for-speeding-up-your-applications/)
- [Programming Optimization - Codecademy](https://www.codecademy.com/resources/docs/general/programming-optimization)

</SectionAccordion>

<SectionAccordion sectionId="sec-6-3" anchorId="63-continuous-integration---software-supply-chain-security" title="6.3 التكامل المستمر — أمن سلسلة التوريد البرمجية" defaultOpen={false}>

## 6.3 التكامل المستمر — أمن سلسلة التوريد البرمجية {#63-continuous-integration---software-supply-chain-security}

<img class="img-right" align="right" width="25%" src="/img/topics/continuous-integration.png"></img>

### الجمهور {#63-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#63-what-you-need-to-know}

- يغطي أمن سلسلة التوريد المخاطر عبر التبعيات وأدوات البناء والنشر ضمن SDLC.

<DevOpsRoleTopics>

- ممارسات أساسية في CI: توقيع التزامات Git، فحص الأسرار، إعداد `SBOM`، تحديث التبعيات عبر `Dependabot` مع تثبيت `commit hash`، فحص SAST، فحص الحاويات والصور، توقيع الصور بـ `Cosign`، وفحص IaC، وتبني `Shift Left Security`.

</DevOpsRoleTopics>

### المصادر {#63-resources}

- [What is software supply chain security? - Red Hat](https://www.redhat.com/en/topics/security/what-is-software-supply-chain-security)
- [The Complete Guide to Software Supply Chain Security - FOSSA](https://fossa.com/learn/software-supply-chain-security)

</SectionAccordion>

<SectionAccordion sectionId="sec-6-4" anchorId="64-infrastructure---multi-environment-architecture" title="6.4 البنية التحتية — معمارية البيئات المتعددة" defaultOpen={false}>

## 6.4 البنية التحتية — معمارية البيئات المتعددة {#64-infrastructure---multi-environment-architecture}

<img class="img-right" align="right" width="25%" src="/img/topics/infrastructure.png"></img>

### الجمهور {#64-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#64-what-you-need-to-know}

- بناء 2–4 بيئات (تطوير، اختبار، تجربة، إنتاج) وفق [Trunk-based development](https://trunkbaseddevelopment.com/).

<DevOpsRoleTopics>

- لكود البنية التحتية، استخدم مجلدات لكل بيئة بدلاً من فروع Git، ووازن بين العزل والتكلفة، وأنشئ قاعدة مشتركة (`common base`) لتمديد البيئات، وقلّل `انحراف البيئات (environment drift)` خصوصاً بين staging والإنتاج، وفعّل تنبيهات التكلفة السحابية.

</DevOpsRoleTopics>

### المصادر {#64-resources}

- [Comparing Git workflows: What you should know - Atlassian](https://www.atlassian.com/git/tutorials/comparing-workflows)
- [How to Manage Multiple Terraform Environments Efficiently - Spacelift](https://spacelift.io/blog/terraform-environments)
- [Multi-tenancy - Kubernetes](https://kubernetes.io/docs/concepts/security/multi-tenancy/)

</SectionAccordion>

<SectionAccordion sectionId="sec-6-5" anchorId="65-containers---kubernetes-operators" title="6.5 الحاويات — مشغلات Kubernetes Operators" defaultOpen={false}>

## 6.5 الحاويات — مشغلات Kubernetes Operators {#65-containers---kubernetes-operators}

<img class="img-right" align="right" width="25%" src="/img/topics/containers.png"></img>

### الجمهور {#65-audience}

<TargetAudience roles={['devops']} />

### ما تحتاج معرفته {#65-what-you-need-to-know}

<DevOpsRoleTopics>

- المشغّل (`Operator`) هو متحكم (`controller`) يراقب موارد مخصصة (`Custom Resources / CRDs`) لأتمتة عمليات اليوم الثاني المعقدة (النسخ الاحتياطي والترقية والتوسع) مثل مشغلات Prometheus وExternalDNS وCert-Manager من [OperatorHub.io](https://operatorhub.io/).

<p align="center">
  <img title="تدفق مشغل Kubernetes" alt="Kubernetes Operator flow" border="0" width="90%" src={require('@site/docs/foundations/module-06/6.5-kubernetes-operator-flow.png').default} />
</p>

</DevOpsRoleTopics>

### المصادر {#65-resources}

- [What is an Operator? - OperatorHub](https://operatorhub.io/what-is-an-operator)
- [How to explain Kubernetes Operators in plain English - The Enterprisers Project](https://enterprisersproject.com/article/2019/2/kubernetes-operators-plain-english)
- [Operator pattern - Kubernetes Docs](https://kubernetes.io/docs/concepts/extend-kubernetes/operator/)
- [Operator Capability Levels - Operator SDK](https://sdk.operatorframework.io/docs/overview/operator-capabilities/)

</SectionAccordion>

<SectionAccordion sectionId="sec-6-6" anchorId="66-continuous-delivery---end-to-end-release-automation" title="6.6 التسليم المستمر — أتمتة الإصدار من البداية للنهاية" defaultOpen={false}>

## 6.6 التسليم المستمر — أتمتة الإصدار من البداية للنهاية {#66-continuous-delivery---end-to-end-release-automation}

<img class="img-right" align="right" width="25%" src="/img/topics/continuous-delivery.png"></img>

### الجمهور {#66-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#66-what-you-need-to-know}

- نوعا الإصدار الرئيسيان هما `Versioned release` (مثل Semantic Versioning `1.0.0`) و`Rolling release`.
- أتمت سجل التغييرات (`Conventional Commits`), واستخدم التوقيع غير المفتاحي عبر `Sigstore/Cosign`, وتنسيق [OCI](https://opencontainers.org/) للمخرجات، وخطط `Rollback` و`Rollforward`.

### المصادر {#66-resources}

- [Continuous integration vs. delivery vs. deployment - Atlassian](https://www.atlassian.com/continuous-delivery/principles/continuous-integration-vs-delivery-vs-deployment)
- [Building an Efficient Release Management Process - Split](https://www.split.io/blog/building-an-efficient-release-management-process/)
- [Helm chart keyless signing with Sigstore/Cosign - Ahmed AbouZaid](https://tech.aabouzaid.com/2023/08/helm-chart-keyless-signing-with-sigstore-cosign.html)

</SectionAccordion>

<SectionAccordion sectionId="sec-6-7" anchorId="67-continuous-deployment---introduction-and-solutions-in-the-market" title="6.7 النشر المستمر — مقدمة والحلول في السوق" defaultOpen={false}>

## 6.7 النشر المستمر — مقدمة والحلول في السوق {#67-continuous-deployment---introduction-and-solutions-in-the-market}

### الجمهور {#67-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#67-what-you-need-to-know}

- `النشر المستمر (Continuous Deployment)` ينشر المخرجات عبر البيئات آلياً أو شبه آلي (مع بوابة موافقة بشرية للإنتاج عند الحاجة).

<DevOpsRoleTopics>

- نمطا CD هما `Push Model` و`Pull Model` (الأخير سائد في Kubernetes عبر [Argo CD](https://argo-cd.readthedocs.io/en/stable/) و[Flux CD](https://fluxcd.io/))، ومن استراتيجيات النشر Rolling وBlue-Green وCanary.

</DevOpsRoleTopics>

### المصادر {#67-resources}

- [Continuous integration vs. delivery vs. deployment - Atlassian](https://www.atlassian.com/continuous-delivery/principles/continuous-integration-vs-delivery-vs-deployment)
- [Continuous Delivery vs Continuous Deployment: Core Differences - BrowserStack](https://www.browserstack.com/guide/continuous-delivery-vs-continuous-deployment)

</SectionAccordion>

<SectionAccordion sectionId="sec-6-8" anchorId="68-continuous-deployment---gitops-and-argo-cd-essentials" title="6.8 النشر المستمر — أساسيات GitOps وArgo CD" defaultOpen={false}>

## 6.8 النشر المستمر — أساسيات GitOps وArgo CD {#68-continuous-deployment---gitops-and-argo-cd-essentials}

<p align="center">
  <img class="section-cover-image" title="حلقة المصالحة" alt="Reconciliation loop" border="0" width="90%" src="/img/reconciliation-loop.png"/>
</p>

### الجمهور {#68-audience}

<TargetAudience roles={['devops']} />

### ما تحتاج معرفته {#68-what-you-need-to-know}

<DevOpsRoleTopics>

- يتخذ `GitOps` من Git **مصدر الحقيقة الوحيد (Single Source of Truth)** بأسلوب تصريحي دون تعديلات يدوية خارج Git.
- يراقب `Argo CD` (وفق نموذج Pull داخل Kubernetes) المستودع لاكتشاف أي انحراف ومصالحة الحالة تلقائياً عبر كائن `Application` لنشر حزم Helm أو Kustomize أو ملفات K8s.

</DevOpsRoleTopics>

:::tip
لا تخلط بين «Argo CD» ومشاريع [Argo](https://argoproj.github.io/) الأخرى مثل «Argo Workflows» و«Argo Rollouts» و«Argo Events».
:::

### المصادر {#68-resources}

- [GitOps Continuous Deployment for cloud native applications - GitOps.tech](https://www.gitops.tech/)
- [Argo CD Best Practices - Argo CD Docs](https://argo-cd.readthedocs.io/en/stable/user-guide/best_practices/)

</SectionAccordion>

<ModuleGateSection
  kind="quiz"
  gateId="quiz-m6"
  anchorId="quiz"
  title="اختبار الوحدة 6"
  subtitle="أكمل واجتز اختبار الوحدة بعد إنهاء جميع الأقسام الرسمية (6.1–6.8)."
>

## اختبار الوحدة 6 {#quiz}

<Quiz data={QuizData}/>

</ModuleGateSection>

<ModuleGateSection
  kind="interview"
  gateId="interview-m6"
  anchorId="interview-questions"
  title="أسئلة المقابلة"
  subtitle="راجع وتدرّب على جميع أسئلة المقابلة الرسمية بعد اجتياز اختبار الوحدة."
>

## أسئلة المقابلة {#interview-questions}

راجع أسئلة المقابلة المرتبطة بـ [الوحدة 6](../../interview/common-questions#module-6).

</ModuleGateSection>

<ModuleGateSection
  kind="hivebox"
  gateId="hivebox-phase-6"
  anchorId="hands-on"
  title="التطبيق العملي — HiveBox المرحلة 6"
  subtitle="يتطلب تأكيداً صريحاً مع أدلة المشروع ومراجعته — ولا يُغلق تلقائياً من قضايا أو مهام GitHub."
>

## التطبيق العملي — HiveBox المرحلة 6 {#hands-on}

اتبع التعليمات في [مشروع HiveBox المرحلة 6](../../projects/hivebox#phase-6).

</ModuleGateSection>

<SupportingActivitiesDrawer moduleNum={6} title="أنشطة وامتدادات SRE Dev الداعمة للوحدة 6">

## مسار SRE Dev — الموثوقية الإنتاجية، حواجز GitOps والتوسع المفاهيمي {#sre-dev-m6}

<p><SourceBadge type="extension" /> <StatusBadge status="Not Started" /></p>

> **المتطلبات المسبقة ومرساة المنصات + SRE (`Gate R4`):** **المتطلبات المسبقة:** `الوحدة 5 + HiveBox المرحلة 5 + إغلاق بوابة Gate R3.` تضيف هذه التمديدات في `المسار ب` هندسة **SRE الإنتاجية (`SLIs/SLOs`, `Error Budgets`, `Postmortems`, `DR`)** و**السياسات ككود** و**اختبارات أداء `k6`** ومقدمات مفاهيمية لـ `Go` و`MCP للقراءة فقط`.

### 1. امتدادات الوحدة 6 الهندسية وأهداف العمق {#1-module-6-engineering-extensions--depth-targets}

| المجال / الممارسة | المسار | العمق المستهدف | التنفيذ التشغيلي وحاجز منع التضخم | الأدلة المطلوبة |
| --- | --- | --- | --- | --- |
| **حسابات SLIs وSLOs وميزانية الأخطاء ودورة الحوادث** *(عملي أساسي)* | <TrackBadge track="Track B: SRE Dev Extension" /> | <DepthBadge depth="Hands-on" /> *(L5)* | حساب مؤشرات التوفر و`p95`، **سياسة تجميد ميزانية الأخطاء**، التنبيهات متعددة النوافذ، و**تدفق فرز الحوادث**. | قواعد تنبيه Prometheus مؤرخة + ورقة Error Budget + لقطة لوحة Grafana SLO. |
| **اختبار الحمل وتحسين الأداء بـ `k6`** | <TrackBadge track="Track B: SRE Dev Extension" /> | <DepthBadge depth="Hands-on" /> *(L5)* | بناء خط أساس حمل (`p50/p95/p99` + نسبة إصابة الكاش) قبل تحسين `Valkey` أو حدود K8s. | ملخص JSON قبل/بعد من `k6` يثبت تحسناً مقاساً في الكمون أو الموارد. |
| **6.3 / 6.6 سلسلة التوريد (`Cosign` + `SBOM` + `Trivy`)** | <TrackBadge track="Track A: Original Roadmap" /> | <DepthBadge depth="Hands-on" /> *(L5)* | توحيد الفحص على `gitleaks` + `Trivy` + `Dependabot` + توقيع `Sigstore Cosign` بدون مفاتيح. | صورة موقعة + مخرج `cosign verify` + مخرج SBOM بالإصدار. |
| **6.8 Pull GitOps (`Argo CD` بعد CI/CD) + `Kyverno` + `NetworkPolicy`** | <TrackBadge track="Track A: Original Roadmap" /> | <DepthBadge depth="Hands-on" /> *(L5)* | مزامنة `Argo CD` فوق مخرجات CI الموثقة + **Rollback/Canary** + سياسات `Kyverno` + `NetworkPolicy` بالرفض الافتراضي. | استعادة الانحراف + اختبار `argocd app rollback` + سجل رفض Kyverno. |
| **شبكة خدمات Istio وتجربة مطور Golden Path** *(مفاهيمي)* | <TrackBadge track="Track B: SRE Dev Extension" /> | <DepthBadge depth="Understand" /> *(L2)* | فهم **Istio** (`mTLS`, تقسيم الحركة، قاطع الدائرة) بعد Ingress/Gateway، ومفهوم Golden Paths. | مذكرة مقارنة بين Ingress وGateway API وIstio Mesh. |
| **تدريب النسخ الاحتياطي والاستعادة DR وتقرير Blameless Postmortem** | <TrackBadge track="Track B: SRE Dev Extension" /> | <DepthBadge depth="Hands-on" /> *(L5)* | تنفيذ تدريب نسخ احتياطي واستعادة موقوت لقياس **`RTO`** و**`RPO`** الفعليين ثم كتابة **Blameless Postmortem**. | سجل استعادة مؤرخ (`RTO/RPO`) + وثيقة Postmortem قابلة للتنفيذ. |
| **6.5 مشغلات مخصصة بلغة `Go` (`Golang` Systems)** | <TrackBadge track="Track B: SRE Dev Extension" /> | <DepthBadge depth="Understand" /> *(L1–L2 -> بعد M7)* | تتطلب 51.6% من أدوار Staff+ لغة Go/Rust/C++. افهم حلقة المصالحة هنا؛ **وأجّل كتابة مشغلات Go لما بعد M7**. | مذكرة مقارنة بين `Helm/Argo CD` وكتابة متحكم `Go`. |
| **مفاهيم AIOps/MCP وMLOps وRAG** *(ترتيب متطلبات صارم)* | <TrackBadge track="Track B: SRE Dev Extension" /> | <DepthBadge depth="Understand" /> *(L2)* | **`Monitoring -> AIOps`** (تشخيص MCP للقراءة فقط بموافقة بشرية)، **`CI/CD -> MLOps`**، و**`LLM -> RAG`** (`مفاهيمي` فقط؛ البناء الكامل بعد M7). | عينة ملخص `Loki/Prom` للقراءة فقط + مخطط تدفق MLOps/RAG. |

### 2. تدريبات الفشل المطلوبة وبوابة المسار المهني (`Gate R4`) {#2-required-failure-drills--career-gate-r4}
1. **عكس انحراف GitOps:** عدّل عدداً أو متغيراً يدوياً بـ `kubectl` -> راقب رصد `Argo CD` لـ OutOfSync والإصلاح الذاتي التصريحي.
2. **اختبار حواجز السياسات والشبكة:** أرسل حاوية بصلاحيات root دون `runAsNonRoot` (يرفضها `Kyverno`) وتحقق من حظر الخروج عبر `NetworkPolicy`.
3. **استعادة النسخ الاحتياطي:** أتلف بيانات S3/المخزن في المختبر -> نفذ كتيب الاستعادة -> تحقق من سلامة البيانات وانشر Blameless Postmortem.
4. **مخرج الجاهزية (`Gate R4`):** يؤهل لمقابلات `Associate Platform Engineer` و`SRE-Informed DevOps Engineer` عبر [بوابات الجاهزية الوظيفية](/sre-dev/career-readiness).

</SupportingActivitiesDrawer>
