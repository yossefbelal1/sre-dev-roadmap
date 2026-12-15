---
title: "الوحدة 4: التوسع — بناء الهيكل"
sidebar_label: "4. التوسع — بناء الهيكل"
description: "مراجعة الأهداف، تطبيق منهجية Twelve-Factor App وأفضل ممارسات REST API، استيعاب Kubernetes، المراقبة، التسليم المستمر، والحوسبة السحابية — مع HiveBox المرحلة 4."
toc_max_heading_level: 2
tags:
  - Planning
  - Code
  - Containers
  - Observability
  - Continuous Integration
  - Continuous Delivery
  - Infrastructure
  - Best Practices
  - Kubernetes
  - Monitoring
  - Cloud Computing
  - Cloud Native
keywords:
  - Planning
  - Code
  - Containers
  - Observability
  - Continuous Integration
  - Continuous Delivery
  - Infrastructure
  - Best Practices
  - Kubernetes
  - Monitoring
  - Cloud Computing
  - Cloud Native
---

import ModuleHeader from '@site/src/components/ModuleHeader';
import {DevOpsRoleTopics, TargetAudience} from '@site/src/components/Audience';
import Quiz from '@site/src/components/Quiz';
import QuizData from '@site/docs/foundations/module-04/module-04-quiz.json';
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
    src={require('@site/docs/foundations/module-04/module-04-overview.png').default} />
</p>

## نظرة عامة على الوحدة {#module-overview}

<ModuleOverviewPanel
  moduleNum={4}
  focusAreasText="التخطيط (12.5%)، البرمجة (25%)، الحاويات (12.5%)، المراقبة (12.5%)، CD (25%)، البنية التحتية (12.5%)"
  objectives={["تطبيق منهجية Twelve-Factor App وأفضل ممارسات REST API مع خطوط CI ناضجة.", "تعلم مفاهيم Kubernetes الأساسية والمراقبة وحلول التسليم المستمر وأساسيات السحابة.", "تسليم HiveBox المرحلة 4 على Kind Kubernetes مع لوحة القياس Telemetry."]}
/>

<SectionAccordion sectionId="sec-4-1" anchorId="41-planning---review-the-goals-and-requirements" title="4.1 التخطيط — مراجعة الأهداف والمتطلبات" defaultOpen={false}>

## 4.1 التخطيط — مراجعة الأهداف والمتطلبات {#41-planning---review-the-goals-and-requirements}

<img class="img-right" align="right" width="25%" src="/img/topics/planning.png"></img>

### الجمهور {#41-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#41-what-you-need-to-know}

- راجع ما أُنجز وما تريد تحقيقه في هذه المرحلة عبر [GitHub Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects).
- حدد نطاق العمل والمخرجات بدقة لتجنب تمدد النطاق، وضع جدولاً زمنياً واقعياً، وشارك الخطة بوضوح ليفهمها أي عضو جديد.

### المصادر {#41-resources}

- [Agile Goal Setting: How to Get Started - Insights for Professionals](https://www.insightsforprofessionals.com/management/leadership/agile-goal-setting-how-to-get-started)
- [Agile Planning: А Step-by-Step Guide with Examples - Businessmap](https://businessmap.io/agile/project-management/planning)

</SectionAccordion>

<SectionAccordion sectionId="sec-4-2" anchorId="42-code---twelve-factor-app-methodology" title="4.2 البرمجة — منهجية Twelve-Factor App" defaultOpen={false}>

## 4.2 البرمجة — منهجية Twelve-Factor App {#42-code---twelve-factor-app-methodology}

<img class="img-right" align="right" width="25%" src="/img/topics/code.png"></img>

### الجمهور {#42-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#42-what-you-need-to-know}

- قدّمت منهجية [Twelve-Factor App](https://12factor.net/) 12 مبدأً أساسياً لبناء تطبيقات ويب حديثة قابلة للتوسع والصيانة في البيئات السحابية:
  1. **Codebase:** قاعدة كود واحدة متتبعة ونشرات متعددة.
  2. **Dependencies:** التصريح الصريح عن الاعتماديات وعزلها.
  3. **Config:** تخزين الإعدادات في متغيرات البيئة.
  4. **Backing services:** معاملة الخدمات المساندة كموارد ملحقة.
  5. **Build, release, run:** فصل صارم بين مراحل البناء والإصدار والتشغيل.
  6. **Processes:** تشغيل التطبيق كعمليات عديمة الحالة (stateless).
  7. **Port binding:** تصدير الخدمات عبر ربط المنافذ.
  8. **Concurrency:** التوسع الأفقي عبر نموذج العمليات.
  9. **Disposability:** إقلاع سريع وإغلاق لطيف (`graceful shutdown`).
  10. **Dev/prod parity:** إبقاء التطوير والتجربة والإنتاج متقاربة قدر الإمكان.
  11. **Logs:** معاملة السجلات كتدفقات أحداث.
  12. **Admin processes:** تشغيل المهام الإدارية كعمليات لمرة واحدة.

### المصادر {#42-resources}

- [The Twelve-Factor App methodology](https://12factor.net/)
- [Beyond the 12 factors: 15-factor cloud-native Java applications - IBM Developer](https://developer.ibm.com/articles/15-factor-applications/)

</SectionAccordion>

<SectionAccordion sectionId="sec-4-3" anchorId="43-code---rest-api-best-practices" title="4.3 البرمجة — أفضل ممارسات REST API" defaultOpen={false}>

## 4.3 البرمجة — أفضل ممارسات REST API {#43-code---rest-api-best-practices}

### الجمهور {#43-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#43-what-you-need-to-know}

- في Unix «كل شيء ملف»، وفي Kubernetes والبرمجيات الحديثة «كل شيء API»!
- تبنّي عقلية `API Thinking` و`API First` يساعدك على تصميم عقود واضحة قبل كتابة التنفيذ.

### المصادر {#43-resources}

- [Best practices for REST API design - Stack Overflow](https://stackoverflow.blog/2020/03/02/best-practices-for-rest-api-design/)
- [Best Practices in API Design - Swagger](https://swagger.io/resources/articles/best-practices-in-api-design/)
- [RESTful API and Event Guidelines - Zalando](https://opensource.zalando.com/restful-api-guidelines)

</SectionAccordion>

<SectionAccordion sectionId="sec-4-4" anchorId="44-continuous-integration---ci-best-practices" title="4.4 التكامل المستمر — أفضل ممارسات CI" defaultOpen={false}>

## 4.4 التكامل المستمر — أفضل ممارسات CI {#44-continuous-integration---ci-best-practices}

<img class="img-right" align="right" width="25%" src="/img/topics/continuous-integration.png"></img>

### الجمهور {#44-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#44-what-you-need-to-know}

- يجب أن تكون خطوط CI مؤتمتة بالكامل، وسريعة (باستخدام الكاش والتوازي)، ومضبوطة التكلفة، ومقيدة بالمسارات المتغيرة، مع إبقاء الفرع الرئيسي `main` قابلاً للنشر دائماً، وتطبيق مبدأ `Fail fast, fix fast` حيث يناسب، وتقريب بيئة الاختبار من الإنتاج.

### المصادر {#44-resources}

- [Continuous integration best practices - GitLab](https://about.gitlab.com/topics/ci-cd/continuous-integration-best-practices/)
- [11 CI/CD Best Practices for DevOps Success - Codefresh](https://codefresh.io/learn/ci-cd/11-ci-cd-best-practices-for-devops-success/)

</SectionAccordion>

<SectionAccordion sectionId="sec-4-5" anchorId="45-containers---kubernetes-overview-and-core-concepts" title="4.5 الحاويات — نظرة عامة ومفاهيم Kubernetes الأساسية" defaultOpen={false}>

## 4.5 الحاويات — نظرة عامة ومفاهيم Kubernetes الأساسية {#45-containers---kubernetes-overview-and-core-concepts}

<img class="img-right" align="right" width="25%" src="/img/topics/containers.png"></img>

### الجمهور {#45-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#45-what-you-need-to-know}

- أصبحت Kubernetes (K8s) المنصة القياسية لتنسيق وإدارة الحاويات في الإنتاج دون قيد لمزود واحد، مع قابلية التوسع والأتمتة وخفض التكلفة.

<DevOpsRoleTopics>

<img title="مفاهيم Kubernetes الأساسية" alt="Kubernetes Core Concepts" class="img-right img-round-corners" align="right" width="40%" src={require('@site/docs/foundations/module-04/4.5-kubernetes-core-concepts.png').default} ></img>

- المفاهيم الأساسية في Kubernetes:
  - **Cluster:** مجموعة عقد مترابطة تتشارك الموارد وتوزع الأحمال.
  - **Node:** وحدة الحوسبة التي تشغّل الـ Pods.
  - **Pod:** المضيف المنطقي الذي يضم حاوية واحدة أو أكثر، وهو أصغر وحدة حوسبة في K8s.

</DevOpsRoleTopics>

### المصادر {#45-resources}

- [Kubernetes in 5 mins - VMware Cloud Native Apps](https://www.youtube.com/watch?v=PH-2FfFD2PU)
- [Learn Kubernetes Basics - Kubernetes Docs](https://kubernetes.io/docs/tutorials/kubernetes-basics/)
- [Introduction to Kubernetes course - Linux Foundation](https://training.linuxfoundation.org/training/introduction-to-kubernetes/)

</SectionAccordion>

<SectionAccordion sectionId="sec-4-6" anchorId="46-observability---monitoring-application-and-infrastructure" title="4.6 المراقبة — مراقبة التطبيق والبنية التحتية" defaultOpen={false}>

## 4.6 المراقبة — مراقبة التطبيق والبنية التحتية {#46-observability---monitoring-application-and-infrastructure}

<img class="img-right" align="right" width="25%" src="/img/topics/observability.png"></img>

### الجمهور {#46-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#46-what-you-need-to-know}

- «**لا يمكنك إدارة ما لا يمكنك قياسه**». ركائز المراقبة الثلاث هي: `السجلات (logs)` و`القياسات (metrics)` و`التتبع (traces)`.

<DevOpsRoleTopics>

- ابدأ صغيراً بالقياسات الأساسية والتنبيهات البسيطة ثم توسع، ومن أشهر الأدوات مفتوحة المصدر: [Prometheus](https://prometheus.io/) و[Grafana](https://grafana.com/).

</DevOpsRoleTopics>

### المصادر {#46-resources}

- [What is observability? - Grafana](https://grafana.com/docs/grafana-cloud/introduction/what-is-observability/)
- [Logs vs Metrics vs Traces - Engineering Fundamentals Playbook](https://microsoft.github.io/code-with-engineering-playbook/observability/log-vs-metric-vs-trace/)
- [The Three Pillars of Observability - Sematext](https://sematext.com/glossary/three-pillars-of-observability/)
- [The Site Reliability Workbook -Chapter 4 - Monitoring](https://sre.google/workbook/monitoring/)

</SectionAccordion>

<SectionAccordion sectionId="sec-4-7" anchorId="47-continuous-delivery---introduction-and-solutions-in-the-market" title="4.7 التسليم المستمر — مقدمة والحلول في السوق" defaultOpen={false}>

## 4.7 التسليم المستمر — مقدمة والحلول في السوق {#47-continuous-delivery---introduction-and-solutions-in-the-market}

<img class="img-right" align="right" width="25%" src="/img/topics/continuous-delivery.png"></img>

### الجمهور {#47-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#47-what-you-need-to-know}

- `التسليم المستمر (Continuous Delivery)` يُجهّز تغييرات الكود آلياً للإصدار عبر البيئات المتعددة بحيث يكون البرنامج قابلاً للنشر دائماً.
- فرّق بين `Continuous Delivery` و`Continuous Deployment` (الأخير يُغطى في الوحدة 6).

:::info
النشر المستمر (Continuous Deployment) يُغطى في الوحدة 6.
:::

### المصادر {#47-resources}

- [The fundamentals of continuous deployment in DevOps - GitHub](https://github.com/resources/articles/devops/ci-cd-deployment)
- [Continuous delivery principles - Atlassian](https://www.atlassian.com/continuous-delivery/principles)

</SectionAccordion>

<SectionAccordion sectionId="sec-4-8" anchorId="48-infrastructure---cloud-computing-and-cloud-native-applications" title="4.8 البنية التحتية — الحوسبة السحابية والتطبيقات السحابية الأصيلة" defaultOpen={false}>

## 4.8 البنية التحتية — الحوسبة السحابية والتطبيقات السحابية الأصيلة {#48-infrastructure---cloud-computing-and-cloud-native-applications}

<img class="img-right" align="right" width="25%" src="/img/topics/infrastructure.png"></img>

### الجمهور {#48-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#48-what-you-need-to-know}

- تنقسم السحابة إلى **Public Cloud** و**Private Cloud** و**Hybrid Cloud**، ونماذج الإدارة الثلاثة الرئيسية هي **IaaS** و**PaaS** و**SaaS**.
- أما `Cloud-Native` فتعني تصميم تطبيقات مرنة وقابلة للتوسع تستفيد من التوفير الآلي للموارد في السحابة والمنصات مثل Kubernetes.

### المصادر {#48-resources}

- [What Is Cloud Computing? - AWS](https://aws.amazon.com/what-is-cloud-computing/)
- [What is Cloud Native? - AWS](https://aws.amazon.com/what-is/cloud-native/)
- [Floci](https://github.com/floci-io/floci) - محاكي AWS محلي مجاني ومفتوح المصدر للتطوير والاختبار وCI.

</SectionAccordion>

<ModuleGateSection
  kind="quiz"
  gateId="quiz-m4"
  anchorId="quiz"
  title="اختبار الوحدة 4"
  subtitle="أكمل واجتز اختبار الوحدة بعد إنهاء جميع الأقسام الرسمية (4.1–4.8)."
>

## اختبار الوحدة 4 {#quiz}

<Quiz data={QuizData}/>

</ModuleGateSection>

<ModuleGateSection
  kind="interview"
  gateId="interview-m4"
  anchorId="interview-questions"
  title="أسئلة المقابلة"
  subtitle="راجع وتدرّب على جميع أسئلة المقابلة الرسمية بعد اجتياز اختبار الوحدة."
>

## أسئلة المقابلة {#interview-questions}

راجع أسئلة المقابلة المرتبطة بـ [الوحدة 4](../../interview/common-questions#module-4).

</ModuleGateSection>

<ModuleGateSection
  kind="hivebox"
  gateId="hivebox-phase-4"
  anchorId="hands-on"
  title="التطبيق العملي — HiveBox المرحلة 4"
  subtitle="يتطلب تأكيداً صريحاً مع أدلة المشروع ومراجعته — ولا يُغلق تلقائياً من قضايا أو مهام GitHub."
>

## التطبيق العملي — HiveBox المرحلة 4 {#hands-on}

اتبع التعليمات في [مشروع HiveBox المرحلة 4](../../projects/hivebox#phase-4).

</ModuleGateSection>

<SupportingActivitiesDrawer moduleNum={4} title="أنشطة وامتدادات SRE Dev الداعمة للوحدة 4">

## امتداد SRE Dev — جسر شبكات السحابة، عمليات K8s، القياس وانضباط التكلفة {#sre-dev-module-04}

<p><SourceBadge type="extension" /> <TrackBadge track="Track B: SRE Dev Extension" /> <StatusBadge status="Not Started" /></p>

> **المتطلبات المسبقة وضبط المسار:** **المتطلبات المسبقة:** `الوحدة 3 + HiveBox المرحلة 3 + إغلاق بوابة Gate R1.` تبقى الأقسام `4.1–4.8` حرفياً ضمن **المسار أ**. يعالج هذا الامتداد النقاط العمياء الثلاث في الوحدة 4 (شبكات السحابة/K8s، تصحيح أعطال K8s الحية، والقياس الواعي بالتكلفة) دون سحب حالة Terraform أو Vault أو عناقيد GPU إلى الوحدة 4.

### أ. عمق مهارات الوحدة 4 (`L1–L6`) والحزمة التقنية المختارة {#a-module-4-skill-depth-l1l6--chosen-stack}

| القدرة / الموضوع | المسار | العمق (`L1–L6`) | الأداة المختارة والمبرر | التحقق المطلوب |
| --- | --- | --- | --- | --- |
| **جسر توجيه Nginx HTTP (`M3 -> M4`)** *(عملي أساسي)* | المسار ب | <DepthBadge depth="Hands-on" /> *(L3)* | تهيئة **`Nginx`** (`proxy_pass`, التوجيه، ترويسات `X-Forwarded-*` وأساسيات TLS) فوق `FastAPI` **قبل Load Balancing وIngress** | تتبع طلب وترويسات `Client -> Nginx -> FastAPI` محلياً |
| **تصميم الأنظمة قبل السحابة والطوابير غير المتزامنة** *(مفاهيمي)* | المسار ب | <DepthBadge depth="Understand" /> *(L2–L3)* | انعدام الحالة، SPOFs، الكاش، REST المتزامن مقابل الطوابير (`RabbitMQ/Kafka`, DLQs، الضغط الخلفي) **قبل سحابة 4.8** | مذكرة معمارية ومقايضة المتزامن مقابل الطوابير |
| **شبكات السحابة والتوفير اليدوي أولاً** *(عملي أساسي)* | المسار ب | <DepthBadge depth="Hands-on" /> *(L3)* | **`CIDR/Subnetting`, جداول التوجيه, `NAT`, `TLS`, SG مقابل NACL** + **إنشاء وهدم AWS VPC/Subnet/SG/Compute/S3 يدوياً قبل Terraform** | تتبع حزمة مكتوب + إثبات هدم يدوي (`$0` موارد يتيمة) |
| **جوهر Kubernetes، الإشارات وتدريبات الفشل** | المسار أ + ب | <DepthBadge depth="Hands-on" /> *(L4)* | **`Kind` + `kubectl` + `Ingress-Nginx`** (إغلاق `SIGTERM` اللطيف، حدود `cgroups/OOM`، وprobes) | تطبيق حي + **3 تقارير RCA لحقن الأعطال + تدريب OOM/SIGTERM** |
| **سياق السحابة الخاصة للمؤسسات (`OpenShift`/`OpenStack`)** | المسار ب | <DepthBadge depth="Awareness" /> *(L1)* | مقارنة `Kind`/K8s مع **`OpenShift`** و**`OpenStack`** في شركات الاتصالات والبنوك (دون عنقود ثانٍ) | مذكرة مقارنة موجزة |
| **المراقبة والإشارات الذهبية** | المسار أ | <DepthBadge depth="Hands-on" /> *(L3–L4)* | **`Prometheus` + `Grafana`** (`/metrics`, الكمون، الأخطاء، التشبع، عمر الحداثة — أساس المراقبة قبل AIOps) | لقطة لوحة حية وأول `SLI` |
| **فحص ملفات K8s الأمني** | المسار ب | <DepthBadge depth="Hands-on" /> *(L3)* | **`Trivy config`** *(فاحص موحد بدلاً من Terrascan)* | `0` أخطاء تهيئة `CRITICAL/HIGH` |
| **تسليم سجل الحاويات CD** | المسار أ | <DepthBadge depth="Hands-on" /> *(L3)* | **`GHCR` + GitHub Actions CD** (دفع وسوم إصدارات غير قابلة للتعديل) | دفع نظيف عند الإصدار/الدمج |
| **معيار المختبر الواعي بالتكلفة** | المسار ب | <DepthBadge depth="Hands-on" /> *(L3–L4)* | **قائمة فحص التكلفة والهدم من 6 نقاط** (بوابة إلزامية قبل AWS) | قائمة موقعة قبل الوحدة 5 |
| **Gateway API ومحاكاة `Floci`** | المسار ب | <DepthBadge depth="Awareness" /> *(L1)* | فهم `Gateway API` كخليفة لـ `Ingress-Nginx` ومحاكيات AWS المحلية | مذكرة مقارنة مفاهيمية فقط |
| **مقدمة بنية الذكاء الاصطناعي** | المسار ب | <DepthBadge depth="Awareness" /> *(L1)* | مقارنة عنق زجاجة APIs (CPU/I-O) مقابل استدلال LLM (GPU/VRAM, `TTFT`, `Tokens/sec`) — **دون مختبرات GPU هنا** | مذكرة نموذج ذهني (`Post-M7`) |

### ب. تدريبات فشل Kubernetes المطلوبة (النجاح + استكشاف الأعطال لـ Gate R2) {#b-required-kubernetes-failure-drills-pass--troubleshoot-for-gate-r2}
لا تكتفِ برؤية `kubectl get pods` خضراء. اكسر وشخّص عمداً باستخدام `kubectl describe` و`kubectl logs` و`kubectl get events`:
1. **`CrashLoopBackOff`:** احقن أمر تشغيل خاطئاً أو متغير بيئة مفقوداً وتتبع رموز خروج الحاوية.
2. **كسر توجيه `Service -> Endpoints -> Pod` / Ingress (`503`):** اكسر محددات التسمية أو `targetPort` واعزل نقاط النهاية الفارغة قبل الإصلاح.
3. **تدهور `Readiness Probe` / `OOMKilled`:** أخطئ تهيئة نقطة الجاهزية أو حد الذاكرة لتتحقق من إزالة نقاط النهاية بأمان وتعافي الـ Pods.

### ج. قائمة التحقق ذات الـ 6 نقاط لمختبرات السحابة الواعية بالتكلفة {#c-cost-aware-cloud-labs-6-point-checklist}
1. جرد **الموارد الدقيقة** المزمع إنشاؤها (`VPC, NAT Gateway, LB, Nodes, Volumes`).
2. تسجيل **التكلفة التقديرية بالساعة/الشهر** (ورصد المصائد الصامتة مثل NAT Gateways وLoad Balancers).
3. التحقق مما إذا كانت هناك **رسوم خمول دائمة** بعد إطفاء الأحمال.
4. تحديد واختبار أوامر **الهدم الآمن (Safe Teardown)** قبل التوفير.
5. تفعيل **تنبيهات الفوترة والميزانية** قبل التجارب السحابية الحقيقية.
6. توثيق **البدائل الأرخص** (`Kind`، بوابة NAT واحدة، وجداول إيقاف غير الإنتاج).

- **مخرج الجاهزية (`Gate R2`):** يفتح مقابلات **`Junior / Associate DevOps Engineer`** و**`Cloud Support Engineer`** و**`Cloud Operations Engineer`** بعد إتمام [مواصفات HiveBox المرحلة 4](../../projects/hivebox) و[بوابة الأدلة Gate R2](/sre-dev/career-readiness).

</SupportingActivitiesDrawer>
