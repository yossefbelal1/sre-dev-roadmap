---
title: "الوحدة 7: مشروع التخرج (Capstone Project)"
sidebar_label: "7. مشروع التخرج"
description: "مشروع ذاتي التوجيه يجمع كل ما تعلمته لبناء مشروع بمستوى صناعي يشمل جمع المتطلبات ووضع الخطة والتنفيذ والمراجعة"
toc_max_heading_level: 2
tags:
  - Code
  - Containers
  - Continuous Delivery
  - Continuous Deployment
  - Continuous Integration
  - DevOps Methodology
  - Infrastructure
  - Observability
  - Operating System
  - Planning
  - Software Production
keywords:
  - Code
  - Containers
  - Continuous Delivery
  - Continuous Deployment
  - Continuous Integration
  - DevOps Methodology
  - Infrastructure
  - Observability
  - Operating System
  - Planning
  - Software Production
---

import ModuleHeader from '@site/src/components/ModuleHeader';
import {DepthBadge, SourceBadge, StatusBadge, TrackBadge} from '@site/src/components/SreDev/Badges';
import {ProgressSeparationDiagram} from '@site/src/components/SreDev/Diagrams';
import {
  ModuleGateSection,
  ModuleOverviewPanel,
  SectionAccordion,
  SupportingActivitiesDrawer,
} from '@site/src/components/Roadmap/ModuleExperience';

<ModuleHeader />

<p align="center">
  <img class="module-overview-image" alt="نظرة عامة على الوحدة" border="0" width="90%"
  src={require('@site/docs/foundations/module-07/module-07-overview.png').default} />
</p>

## نظرة عامة على الوحدة {#module-overview}

<ModuleOverviewPanel
  moduleNum={7}
  focusAreasText="المتطلبات (20%)، التخطيط (15%)، التنفيذ (40%)، المراجعة (25%)"
  objectives={["تحديد المتطلبات وتخطيط المعمارية وتنفيذ ومراجعة مشروع تخرج DevOps شامل بشكل مستقل.", "تطبيق GitOps والأسس التراكمية عبر SDLC كاملة مع المزاوجة (pairing) والدفاع النهائي."]}
/>

:::warning
على عكس [مشروع HiveBox](../../projects/hivebox/) حيث يُوصى بالمزاوجة (pairing)، فإن **مشروع التخرج هذا لا يمكن إنجازه دون مزاوجة مع شخص أكثر خبرة منك!**
:::

:::tip
يجب أن يتبع هذا المشروع منهجية MVP نفسها ويعمل على مراحل وتذكّر دائماً ... **Make it work, make it right, then make it fast!**
:::

<SectionAccordion sectionId="sec-7-1" anchorId="71-requirements" title="7.1 المتطلبات" defaultOpen={false}>

## 7.1 المتطلبات {#71-requirements}

- الهدف من هذه المرحلة هو جمع متطلبات المشروع.
- ابتكر فكرة المشروع بحيث تكون شاملة وتغطي معظم ما تعلمته.
- حدّد نطاق المشروع وأهدافه والمتطلبات الوظيفية وغير الوظيفية ومؤشرات النجاح (KPIs).

</SectionAccordion>

<SectionAccordion sectionId="sec-7-2" anchorId="72-plan" title="7.2 الخطة" defaultOpen={false}>

## 7.2 الخطة {#72-plan}

- اختر منهجية التخطيط الرشيقة المناسبة.
- أنشئ خارطة طريق عالية المستوى للمشروع، وحدّد الحزمة التقنية، والجدول الزمني، وتقييم المخاطر.

</SectionAccordion>

<SectionAccordion sectionId="sec-7-3" anchorId="73-implementation" title="7.3 التنفيذ" defaultOpen={false}>

## 7.3 التنفيذ {#73-implementation}

- نفّذ الجوانب التقنية للمشروع بتوثيق كامل يتيح لأي شخص تشغيله وإعادة إنتاجه بسهولة.
- يجب أن يغطي جميع مجالات التركيز السابقة ويتبع أسلوب GitOps بالكامل دون أي عمل سحري خارج مستودع Git!

</SectionAccordion>

<SectionAccordion sectionId="sec-7-4" anchorId="74-review" title="7.4 المراجعة" defaultOpen={false}>

## 7.4 المراجعة {#74-review}

- راجع مخرجات المشروع وطابق كل مرحلة من الخطة مع التنفيذ الفعلي.
- أجرِ مراجعة استرجاعية نهائية وحدّد الأعمال المستقبلية واكتب الدروس المستفادة.

</SectionAccordion>

<ModuleGateSection
  kind="interview"
  gateId="interview-m7"
  anchorId="interview-questions"
  title="أسئلة المقابلة"
  subtitle="راجع وتدرّب على جميع أسئلة المقابلة الرسمية بعد اجتياز اختبار الوحدة."
>

## أسئلة المقابلة {#interview-questions}

راجع أسئلة المقابلة المرتبطة بـ [الوحدة 7](../../interview/common-questions#module-7).

</ModuleGateSection>

<ModuleGateSection
  kind="hivebox"
  gateId="hivebox-phase-7"
  anchorId="hands-on"
  title="التطبيق العملي — HiveBox المرحلة 7 ومشروع التخرج"
  subtitle="يتطلب تأكيداً صريحاً بأدلة كاملة لمشروع التخرج وHiveBox المرحلة 7."
>

## التطبيق العملي — HiveBox المرحلة 7 ومشروع التخرج {#hands-on}

اتبع دليل [مشروع HiveBox المرحلة 7](../../projects/hivebox#phase-7) للانتقال إلى مشروع التخرج المستقل.

</ModuleGateSection>

<SupportingActivitiesDrawer moduleNum={7} title="أنشطة وامتدادات SRE Dev الداعمة للوحدة 7">

## مسار SRE Dev — مواصفات مشروع التخرج (`بوابة المنصة المستقلة Gate R5`) {#sre-dev-m7}

<p><SourceBadge type="extension" /> <StatusBadge status="Not Started" /></p>

> **المتطلبات المسبقة والقاعدة المعمارية الصارمة:** **المتطلبات المسبقة:** `الوحدة 6 + مراحل HiveBox 1–6 + إغلاق بوابة Gate R4.` تبقى الوحدة 7 الرسمية أعلاه كـ **`المسار أ`**. على عكس `HiveBox` (المراحل 1–6)، **يجب بناء مشروع التخرج هذا (`المسار ب`) في مستودع مستقل مخصص** (`وليس` داخل `HiveBox`) لإثبات إتقان الهندسة المستقل (`L5 Advanced -> L6 Architecture`) قبل فتح **تخصص البنية التحتية للذكاء الاصطناعي بعد M7 (`المراحل A–D`)**.

<ProgressSeparationDiagram />

### 1. مخرجات مشروع التخرج الإلزامية (`كل المخرجات الـ 11 مطلوبة لاجتياز Gate R5`) {#1-mandatory-capstone-deliverables-all-11-required-to-pass-gate-r5}

| # | مجال المخرج | التنفيذ والعمق المطلوبان | معيار القبول (نجاح / فشل) |
| --- | --- | --- | --- |
| **1** | **المعمارية ومخططات التصميم** | سياق النظام الكامل، طوبولوجيا الشبكة (`VPC/Ingress/Namespace/Storage`)، مسارات الطلب والقياس، ونطاقات الفشل (`L5–L6`). | تتبع الحزمة والمصادقة والكاش والتنبيهات بوضوح دون مربعات شعارات غير مبررة. |
| **2** | **سجلات القرارات المعمارية (`3–5 ADRs`)** | توثيق `Context -> Options -> Decision -> Trade-offs & Risks` لوقت التشغيل وIaC والحالة وGitOps والتكلفة. | يجب أن تذكر البدائل المرفوضة أسباباً هندسية ملموسة. |
| **3** | **البنية ككود (`Terraform` + `KMS`)** | `Terraform` معياري لـ VPC وأدوار IAM OIDC وخلفية S3 مشفرة بـ KMS مع القفل و`Plan-in-PR`. | إثبات نظيف لـ `plan` و`apply` و**الهدم النظيف** دون مصائد تكلفة يتيمة. |
| **4** | **نشر منصة Kubernetes** | عنقود قابل لإعادة الإنتاج (`Kind` + سحابي)، `Helm`/`Kustomize`، `requests/limits`، فحوصات `liveness/readiness`، وإغلاق `SIGTERM`. | صفر أحمال جذرية `root`؛ وتعافي الـ Pods حتمياً. |
| **5** | **CI/CD وPull GitOps وقالب Golden Path (`Argo CD`)** | اختبارات + كاش + بناء واحد + مزامنة `Argo CD` لـ dev/staging/prod + **قالب بدء Golden Path خفيف**. | مصالحة التعديلات اليدوية تلقائياً عبر `Argo CD`؛ وتوليد خدمة جديدة من القالب بسهولة. |
| **6** | **ضوابط الأمن وسلسلة التوريد** | `gitleaks` و`Trivy fs/image/config` و`SBOM` وتواقيع `Cosign` وسياسات `Kyverno` و`NetworkPolicy`. | فشل تلقائي لأي سر مسرب أو Pod بصلاحيات root أو خروج شبكي غير مصرح به. |
| **7** | **المراقبة وحوكمة SLO** | الإشارات الذهبية + `Prometheus + Grafana`، سجلات `Loki` مع `trace_id`، وعي `OTel`، و**`SLIs/SLOs/Error Budget`**. | انطلاق التنبيه عند حقن `5xx`/كمون وارتباطه المباشر بكتيب التشغيل Runbook. |
| **8** | **حقن الأعطال واستكشافها** | تجارب أعطال محكومة (انقطاع تبعية، فشل probe، انهيار Pod، انحراف تهيئة) + تقارير RCA. | عزل السبب الجذري عبر القياسات وإصلاحه نظيفاً عبر Git PR. |
| **9** | **النسخ الاحتياطي والتعافي من الكوارث (`RTO/RPO`)** | نسخ احتياطي آلي للحالة + تدريب استعادة موقوت في بيئة نظيفة مع التحقق من التكامل. | تسجيل **`RTO` و`RPO`** المقاسين بصدق مقابل الهدف + سجل استعادة موثق. |
| **10** | **تحليل الأداء والتكلفة (`k6 + FinOps`)** | اختبار حمل `k6` (`p50/p95/p99` + RPS) مقترناً بـ `AWS Budget Alert` + **ورقة التكلفة الشهرية FinOps**. | إثبات أثر ضبط أحجام الموارد + محركات التكلفة الشهرية. |
| **11** | **العرض التقني وكتيبات التشغيل** | ملف `README.md` قابل لإعادة الإنتاج، **3+ Runbooks تشغيلية**، ودفاع معماري مسجل/مباشر لمدة 15 دقيقة. | قدرة المراجع على إعادة بناء البيئة وتحدي أي افتراض فشل أو تكلفة. |

### 2. نطاق مشروع التخرج ومخرج الجاهزية (`Gate R5`) {#2-capstone-scope--employability-outcome-gate-r5}
* **المسارات المفتوحة (`Gate R5`):** جاهزية كاملة لمقابلات **`Platform Engineer`** و**`Infrastructure Engineer`** عبر مصر (`السوق 1`)، والعمل عن بُعد العالمي (`السوق 2`)، والانتقال الدولي (`السوق 3`) مع **ATS `CV v3.0`**.
* **حدود البوابة الصارمة:** فقط **بعد اجتياز Gate R5** يُفتح رسمياً مسار **[تخصص البنية التحتية للذكاء الاصطناعي بعد M7](/sre-dev/ai-infrastructure)** (`vLLM`, `CUDA/MIG`, `DCGM`, `RDMA`, `LiteLLM`).
* طابق عملك مع **[خريطة الكفاءات التسع](/sre-dev/platform-and-sre)** و**[مصفوفة أمن السحابة وFinOps](/sre-dev/cloud-security-finops)**.

</SupportingActivitiesDrawer>
