---
title: "الوحدة 5: التحول — إتمام البنية"
sidebar_label: "5. التحول — إتمام البنية"
description: "تنقيح الأهداف، التكامل مع الأنظمة الخارجية، كتابة اختبارات التكامل، استخدام البنية ككود Terraform، إدارة تهيئة Kubernetes بـ Helm وKustomize، تجميع السجلات وأفضل ممارسات CD — مع HiveBox المرحلة 5."
toc_max_heading_level: 2
tags:
  - Best Practices
  - Code
  - Containers
  - Continuous Delivery
  - Infrastructure
  - Infrastructure as Code
  - Integration Tests
  - Kubernetes
  - Logging
  - Observability
  - Planning
keywords:
  - Best Practices
  - Code
  - Containers
  - Continuous Delivery
  - Infrastructure
  - Infrastructure as Code
  - Integration Tests
  - Kubernetes
  - Logging
  - Observability
  - Planning
---

import ModuleHeader from '@site/src/components/ModuleHeader';
import {DevOpsRoleTopics, TargetAudience} from '@site/src/components/Audience';
import Quiz from '@site/src/components/Quiz';
import QuizData from '@site/docs/foundations/module-05/module-05-quiz.json';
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
    src={require('@site/docs/foundations/module-05/module-05-overview.png').default} />
</p>

## نظرة عامة على الوحدة {#module-overview}

<ModuleOverviewPanel
  moduleNum={5}
  focusAreasText="التخطيط (12.5%)، البرمجة (25%)، البنية التحتية (25%)، الحاويات (12.5%)، المراقبة (12.5%)، CD (12.5%)"
  objectives={["التكامل مع الأنظمة الخارجية وكتابة اختبارات التكامل.", "تطبيق IaC عبر Terraform وإدارة تهيئة Kubernetes وتجميع السجلات وأفضل ممارسات CD.", "تسليم معمارية السحابة ذات الحالة وIaC لمشروع HiveBox المرحلة 5."]}
/>

<SectionAccordion sectionId="sec-5-1" anchorId="51-planning---refine-the-goals-and-requirements" title="5.1 التخطيط — تنقيح الأهداف والمتطلبات" defaultOpen={false}>

## 5.1 التخطيط — تنقيح الأهداف والمتطلبات {#51-planning---refine-the-goals-and-requirements}

<img class="img-right" align="right" width="25%" src="/img/topics/planning.png"></img>

### الجمهور {#51-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#51-what-you-need-to-know}

- في هذه المرحلة لديك [مشروع](../../projects/hivebox) يعمل؛ حان وقت صقله وتنقيحه وفق أهداف العمل وملاحظات المستخدمين (والفرق الداخلية وضمان الجودة) وبناء حلقات تغذية راجعة مستمرة.

### المصادر {#51-resources}

- [Backlog Refinement Guide: How to & tips to be successful - Atlassian](https://www.atlassian.com/agile/scrum/backlog-refinement)
- [5 Strategies for Product Backlog Refinement - Scrum.org](https://www.scrum.org/resources/blog/5-strategies-product-backlog-refinement)

</SectionAccordion>

<SectionAccordion sectionId="sec-5-2" anchorId="52-code---working-with-external-systems" title="5.2 البرمجة — العمل مع الأنظمة الخارجية" defaultOpen={false}>

## 5.2 البرمجة — العمل مع الأنظمة الخارجية {#52-code---working-with-external-systems}

<img class="img-right" align="right" width="25%" src="/img/topics/code.png"></img>

### الجمهور {#52-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#52-what-you-need-to-know}

- عند التكامل برمجياً مع أنظمة خارجية (APIs، قواعد بيانات، خدمات سحابية): استخدم SDK رسمياً عند توفره، وعالج الأخطاء وحدود المعدل (`exponential backoff`)، والردود المقسمة (`pagination`)، واستخدم الكاش والاتصالات الآمنة والتواصل غير المتزامن عبر طوابير الرسائل عند الحاجة.

### المصادر {#52-resources}

- [System Integration: Types, Approaches, and Implementation Steps - AltexSoft](https://www.altexsoft.com/blog/system-integration/)
- [System Integration vs Software Development - Budibase](https://budibase.com/blog/app-building/system-integration-vs-software-development/)

</SectionAccordion>

<SectionAccordion sectionId="sec-5-3" anchorId="53-code---writing-integration-tests" title="5.3 البرمجة — كتابة اختبارات التكامل" defaultOpen={false}>

## 5.3 البرمجة — كتابة اختبارات التكامل {#53-code---writing-integration-tests}

### الجمهور {#53-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#53-what-you-need-to-know}

- يتحقق `اختبار التكامل (Integration Test)` من عمل المكونات معاً: ابدأ باختبارات بسيطة، استخدم أنظمة حقيقية قدر الإمكان (كحاويات قواعد البيانات)، واختبر مساري النجاح والفشل معاً في بيئة مقاربة للإنتاج وادمجها في CI/CD.

### المصادر {#53-resources}

- [What is Integration Testing - BrowserStack](https://www.browserstack.com/guide/integration-testing)
- [The Complete Guide to Integration Testing - HubSpot](https://blog.hubspot.com/marketing/integration-testing)

</SectionAccordion>

<SectionAccordion sectionId="sec-5-4" anchorId="54-infrastructure---infrastructure-as-code-and-configuration-management" title="5.4 البنية التحتية — البنية ككود وإدارة التهيئة" defaultOpen={false}>

## 5.4 البنية التحتية — البنية ككود وإدارة التهيئة {#54-infrastructure---infrastructure-as-code-and-configuration-management}

<img class="img-right" align="right" width="25%" src="/img/topics/infrastructure.png"></img>

### الجمهور {#54-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#54-what-you-need-to-know}

- تتيح `البنية ككود (IaC)` إدارة الشبكات والخوادم والتخزين عبر ملفات تعريفية مقروءة آلياً محفوظة في `Git` وفق مبادئ: **Idempotent** (نفس النتيجة عند كل تشغيل)، و**Declarative** (وصف الحالة المطلوبة)، عبر لغات DSL مثل [Terraform](https://www.terraform.io/) و[Crossplane](https://www.crossplane.io/) أو لغات برمجة مثل [Pulumi](https://www.pulumi.com/).

<DevOpsRoleTopics>

- يُفضَّل الأسلوب التصريحي (DSL) وتجنب السكربتات الأمرية لبناء IaC، وفي عصر الحاويات قلّ الاعتماد على أدوات إدارة التهيئة مثل Ansible لصالح منظومة الحاويات.

</DevOpsRoleTopics>

### المصادر {#54-resources}

- [What is Infrastructure as Code? - IaC Explained - AWS](https://aws.amazon.com/what-is/iac/)
- [What is Infrastructure as Code with Terraform? | HashiCorp](https://developer.hashicorp.com/terraform/tutorials/aws-get-started/infrastructure-as-code)

</SectionAccordion>

<SectionAccordion sectionId="sec-5-5" anchorId="55-infrastructure---terraform-essentials" title="5.5 البنية التحتية — أساسيات Terraform" defaultOpen={false}>

## 5.5 البنية التحتية — أساسيات Terraform {#55-infrastructure---terraform-essentials}

### الجمهور {#55-audience}

<TargetAudience roles={['devops']} />

### ما تحتاج معرفته {#55-what-you-need-to-know}

<DevOpsRoleTopics>

- يتميز Terraform بخصائص: **قابلية التوسع** (`Providers`)، **التصريحية** (`HCL`)، **الحالة** (`terraform.tfstate`)، و**النمطية** (`Modules`).
- لا تستخدم ملفات حالة محلية في بيئات العمل أبداً؛ خزّن الحالة على خدمة متوافقة مع S3، واستفد من وحدات [Terraform Registry](https://registry.terraform.io/)، وافصل إدارة البنية (Terraform) عن نشر التطبيقات داخل Kubernetes، وطبّق فحوصات التنسيق والتحقق والأمن في CI.

</DevOpsRoleTopics>

### المصادر {#55-resources}

- [Terraform Tutorial – Getting Started With Terraform - Spacelift](https://spacelift.io/blog/terraform-tutorial)
- [Terraform Tutorial for Beginners + Labs: Complete Step by Step Guide! - KodeKloud](https://www.youtube.com/watch?v=YcJ9IeukJL8)
- [Validate, format, lint, secure, and test Terraform IaC - Ahmed AbouZaid](https://tech.aabouzaid.com/2020/04/validate-format-lint-and-test-terraform-iac-ci.html)

</SectionAccordion>

<SectionAccordion sectionId="sec-5-6" anchorId="56-containers---kubernetes-configuration-management" title="5.6 الحاويات — إدارة تهيئة Kubernetes" defaultOpen={false}>

## 5.6 الحاويات — إدارة تهيئة Kubernetes {#56-containers---kubernetes-configuration-management}

<img class="img-right" align="right" width="25%" src="/img/topics/containers.png"></img>

### الجمهور {#56-audience}

<TargetAudience roles={['devops']} />

### ما تحتاج معرفته {#56-what-you-need-to-know}

<DevOpsRoleTopics>

- من أشهر أدوات إدارة تهيئة Kubernetes: [Plain-Kubectl](https://kubernetes.io/docs/reference/kubectl/) و[Kustomize](https://kustomize.io) (ترقيع ودمج الملفات دون قوالب) و[Helm](https://helm.sh/) (إدارة حزم بالقوالب).

</DevOpsRoleTopics>

### المصادر {#56-resources}

- [Application Configuration Management in Kubernetes - Giant Swarm](https://www.giantswarm.io/blog/application-configuration-management-in-kubernetes/)
- [Managing Kubernetes Resources with Kustomize - INNOQ](https://www.innoq.com/en/blog/2022/04/kustomize-introduction/)
- [Introduction to Helm - Helm Docs](https://helm.sh/docs/intro/)
- [3 ways to customize off-the-shelf Helm charts with Kustomize - Ahmed AbouZaid](https://tech.aabouzaid.com/2020/09/3-ways-to-customize-off-the-shelf-helm-charts-with-kustomize-kubernetes.html)

</SectionAccordion>

<SectionAccordion sectionId="sec-5-7" anchorId="57-observability---log-aggregation-systems" title="5.7 المراقبة — أنظمة تجميع السجلات" defaultOpen={false}>

## 5.7 المراقبة — أنظمة تجميع السجلات {#57-observability---log-aggregation-systems}

<img class="img-right" align="right" width="25%" src="/img/topics/observability.png"></img>

### الجمهور {#57-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#57-what-you-need-to-know}

- السجلات (Logs) هي الركيزة الثانية للمراقبة؛ وجود نظام مركزي لتجميع السجلات يسهل التصحيح وربط الأحداث وإدارة الاحتفاظ بالبيانات. تعرّف على السجلات `Structured` و`Unstructured` و`Semi-Structured`.

<DevOpsRoleTopics>

- استخدم السجلات المهيكلة (`Structured`) دائماً، وأثرِها بالبيانات الوصفية، واخفِ البيانات الحساسة (GDPR)، واجمع السجلات ذات الصلة فقط لتجنب «مستنقع السجلات»، مع حلول مثل [Grafana Loki](https://grafana.com/oss/loki/).

</DevOpsRoleTopics>

### المصادر {#57-resources}

- [The Three Pillars of Observability - Sematext](https://sematext.com/glossary/three-pillars-of-observability/)
- [Log Aggregation: Everything You Need to Know for Aggregating Log Data - Splunk](https://www.splunk.com/en_us/blog/learn/log-aggregation.html)
- [What are unstructured, structured, and semi-structured data types? - Matillion](https://www.matillion.com/blog/what-are-unstructured-structured-and-semi-structured-data-types)

</SectionAccordion>

<SectionAccordion sectionId="sec-5-8" anchorId="58-continuous-delivery---cd-best-practices" title="5.8 التسليم المستمر — أفضل ممارسات CD" defaultOpen={false}>

## 5.8 التسليم المستمر — أفضل ممارسات CD {#58-continuous-delivery---cd-best-practices}

<img class="img-right" align="right" width="25%" src="/img/topics/continuous-delivery.png"></img>

### الجمهور {#58-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#58-what-you-need-to-know}

- أتمت خط التسليم المستمر، وقلّل الانحراف بين بيئات الاختبار والإنتاج، وابنِ المخرج مرة واحدة (`build once`) ورقّه عبر المراحل، وعامل مراحل CD كالإنتاج، واجمع تغذية المستخدمين والمطورين، واستخدم GitHub Actions للتسليم المستمر هنا.

### المصادر {#58-resources}

- [How to keep up with CI/CD best practices - Continuous delivery best practices - GitLab](https://about.gitlab.com/blog/2022/02/03/how-to-keep-up-with-ci-cd-best-practices/#continuous-delivery-best-practices)
- [What is Continuous Delivery? Tools and Best Practices - XenonStack](https://www.xenonstack.com/insights/what-is-continuous-delivery)

</SectionAccordion>

<ModuleGateSection
  kind="quiz"
  gateId="quiz-m5"
  anchorId="quiz"
  title="اختبار الوحدة 5"
  subtitle="أكمل واجتز اختبار الوحدة بعد إنهاء جميع الأقسام الرسمية (5.1–5.8)."
>

## اختبار الوحدة 5 {#quiz}

<Quiz data={QuizData}/>

</ModuleGateSection>

<ModuleGateSection
  kind="interview"
  gateId="interview-m5"
  anchorId="interview-questions"
  title="أسئلة المقابلة"
  subtitle="راجع وتدرّب على جميع أسئلة المقابلة الرسمية بعد اجتياز اختبار الوحدة."
>

## أسئلة المقابلة {#interview-questions}

راجع أسئلة المقابلة المرتبطة بـ [الوحدة 5](../../interview/common-questions#module-5).

</ModuleGateSection>

<ModuleGateSection
  kind="hivebox"
  gateId="hivebox-phase-5"
  anchorId="hands-on"
  title="التطبيق العملي — HiveBox المرحلة 5"
  subtitle="يتطلب تأكيداً صريحاً مع أدلة المشروع ومراجعته — ولا يُغلق تلقائياً من قضايا أو مهام GitHub."
>

## التطبيق العملي — HiveBox المرحلة 5 {#hands-on}

اتبع التعليمات في [مشروع HiveBox المرحلة 5](../../projects/hivebox#phase-5).

</ModuleGateSection>

<SupportingActivitiesDrawer moduleNum={5} title="أنشطة وامتدادات SRE Dev الداعمة للوحدة 5">

## مسار SRE Dev — حوكمة IaC وموثوقية التبعيات وضبط التكلفة {#sre-dev-m5}

<p><SourceBadge type="extension" /> <StatusBadge status="Not Started" /></p>

> **الحدود التسلسلية (`Gate R3`):** تبقى الأقسام الرسمية `5.1–5.8` حرفياً كما هي. تبدأ الوحدة `5` **بعد** اجتياز **الوحدة 4 + HiveBox المرحلة 4 (`Gate R2`)**. جميع الإضافات أدناه هي امتدادات `المسار ب` المتوافقة مع مفاهيم الوحدة 5.

### 1. فصل المسارات في الوحدة 5 والعمق الهندسي (`L1–L6`) {#1-module-5-track-separation--engineering-depth-l1l6}

| المجال / الممارسة | المسار | العمق المستهدف | الامتداد التشغيلي وحاجز منع التضخم | الأدلة المطلوبة |
| --- | --- | --- | --- | --- |
| **5.5 وحدات Terraform، الحالة البعيدة وتشفير `KMS`** *(بعد التوفير اليدوي)* | <TrackBadge track="Track A: Original Roadmap" /> | <DepthBadge depth="Hands-on" /> *(L4–L5)* | أداة IaC واحدة (`Terraform`) تحول عمل VPC/IAM اليدوي إلى كود مع حالة S3 بعيدة، قفل، **تشفير `KMS` عند السكون**، و**`Plan-in-PR`**. | طلب PR نظيف يظهر `fmt`, `validate`, `Trivy config`, حالة مشفرة بـ KMS, `plan`, `apply` و`destroy`. |
| **إدارة تهيئة Ansible، تعدد السحب وServerless** *(مفاهيمي)* | <TrackBadge track="Track B: SRE Dev Extension" /> | <DepthBadge depth="Understand" /> *(L2)* | مقارنة توفير البنية (`Terraform`) مقابل تهيئة النظام (`Ansible`)، وخريطة **`AWS <-> GCP <-> Azure`**، وتقييم **Serverless (`Lambda/Cloud Run`)** بعد الحوسبة/الشبكات/التخزين. | جدول مقارنة 3 سحب + مذكرة مقايضة Serverless مقابل K8s وTerraform مقابل Ansible. |
| **5.6 فصل Helm وKustomize** | <TrackBadge track="Track A: Original Roadmap" /> | <DepthBadge depth="Hands-on" /> *(L4)* | استخدام `Helm` للحزم الجاهزة و`Kustomize` لتعديلات البيئات دون تكرار الملفات عبر الفروع. | فرق تراكب dev/staging قابل لإعادة الإنتاج عبر `kubectl kustomize`. |
| **بنية AWS الأساسية + تنبيهات الميزانية** | <TrackBadge track="Track B: SRE Dev Extension" /> | <DepthBadge depth="Hands-on" /> *(L4)* | توفير VPC حقيقية، شبكات فرعية خاصة/عامة، دور OIDC لـ CI، IAM بأقل صلاحية، و**تنبيهات ميزانية AWS**. | صفر مفاتيح IAM ثابتة في GitHub Secrets + لقطة تنبيه الفوترة + إثبات الهدم. |
| **الأنظمة الموزعة و`/readyz` ذو الحالة (`PostgreSQL`, `Valkey`, `S3`)** | <TrackBadge track="Track B: SRE Dev Extension" /> | <DepthBadge depth="Hands-on" /> *(L4)* | مفاهيم **`Consistency`, `Replication`, `Partitioning`, `Backpressure`** + فصل `/readyz` عملياً (`Valkey` + `S3` + وعي النسخ الاحتياطي). | اختبار تكامل يثبت إرجاع `/readyz` لـ `503` بنظافة + مذكرة ADR لأنماط الفشل. |
| **5.7 السجلات المهيكلة (`Loki + trace_id`) ومفاهيم `OpenTelemetry`** | <TrackBadge track="Track A: Original Roadmap" /> | <DepthBadge depth="Hands-on" /> *(L4)* | إصدار سجلات JSON تحمل `trace_id` إلى `Grafana Loki`، وفهم تعميم **`OpenTelemetry` (`SDK/Collector/Spans`)** للتتبع الموزع. | لقطة Loki تعزل طلباً فاشلاً عبر `trace_id` + مذكرة `trace_id vs OTel Span`. |
| **سجلا ADR `#4` و`#5` + ورقة الوعي بالتكلفة** | <TrackBadge track="Track B: SRE Dev Extension" /> | <DepthBadge depth="Hands-on" /> *(L5)* | توثيق نطاق تأثير AWS NAT/الشبكات الفرعية ومقايضات التبعيات ذات الحالة. | `docs/adr/004-*.md`, `docs/adr/005-*.md` + قائمة التكلفة المحدثة. |

### 2. تدريبات الفشل العملية وجاهزية المقابلة (`Gate R3`) {#2-required-practical-failure-drills--interview-readiness-gate-r3}
1. **عزل انقطاع الكاش/التخزين:** أوقف `Valkey` أو اسحب صلاحيات S3 -> أثبت إرجاع `/readyz` لرمز `503`، وإزالة نقاط النهاية، وكشف السبب عبر `trace_id` في `Loki`.
2. **فحص قفل وانحراف حالة Terraform:** أنتج انحرافاً آمناً يدوياً -> افحص فرق `terraform plan` دون `-auto-approve` أعمى -> عالجه تصريحياً.
3. **تدقيق التكلفة اليتيمة:** جرد الموارد بعد المختبر لإثبات صفر بوابات NAT يتيمة (`~$32/شهر`) أو أحجام EBS أو Load Balancers عالقة.
4. **مخرج الجاهزية (`Gate R3`):** يفتح مقابلات `DevOps Engineer` و`Cloud Infrastructure Engineer` مع `ATS CV v2.0` وتنفيذ [HiveBox المرحلة 5](../../projects/hivebox).

</SupportingActivitiesDrawer>
