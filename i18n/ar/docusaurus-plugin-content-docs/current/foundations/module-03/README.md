---
title: "الوحدة 3: البداية — وضع الأساس"
sidebar_label: "3. البداية — وضع الأساس"
description: "تحديد الأهداف وترتيب أولويات المتطلبات، التعمق في نمطية الكود والاختبارات وضمان الجودة، كتابة اختبارات الوحدة، أفضل ممارسات Docker، وبوابات الجودة في CI عبر GitHub Actions — مع HiveBox المرحلة 3."
toc_max_heading_level: 2
tags:
  - Best Practices
  - Code
  - Containers
  - Continuous Integration
  - Development
  - Docker
  - GitHub Actions
  - Planning
  - Testing
  - Unit Test
keywords:
  - Best Practices
  - Code
  - Containers
  - Continuous Integration
  - Development
  - Docker
  - GitHub Actions
  - Planning
  - Testing
  - Unit Test
---

import ModuleHeader from '@site/src/components/ModuleHeader';
import {DevOpsRoleTopics, TargetAudience} from '@site/src/components/Audience';
import Quiz from '@site/src/components/Quiz';
import QuizData from '@site/docs/foundations/module-03/module-03-quiz.json';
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
    src={require('@site/docs/foundations/module-03/module-03-overview.png').default} />
</p>

## نظرة عامة على الوحدة {#module-overview}

<ModuleOverviewPanel
  moduleNum={3}
  focusAreasText="التخطيط (12.5%)، البرمجة (37.5%)، الحاويات (12.5%)، التكامل المستمر (37.5%)"
  objectives={["تحديد المتطلبات ونمطية الكود وممارسات ضمان الجودة واختبارات الوحدة.", "تطبيق أفضل ممارسات Docker وبناء بوابات جودة CI عبر GitHub Actions.", "تسليم واجهة REST API وأتمتة CI لمشروع HiveBox المرحلة 3."]}
/>

<SectionAccordion sectionId="sec-3-1" anchorId="31-planning---define-goals-and-requirements" title="3.1 التخطيط — تحديد الأهداف والمتطلبات" defaultOpen={false}>

## 3.1 التخطيط — تحديد الأهداف والمتطلبات {#31-planning---define-goals-and-requirements}

<img class="img-right" align="right" width="25%" src="/img/topics/planning.png"></img>

### الجمهور {#31-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#31-what-you-need-to-know}

- الخطوة الأولى في أي عمل هي التخطيط بدءاً بتحديد الأهداف والمتطلبات.
- اختر منهجية Agile المناسبة (Scrum, Kanban, Scrumban إلخ)؛ ولنلتزم بـ Kanban.
- وثّق أثناء العمل وافترض دائماً أن شخصاً آخر سيقرأ مشروعك في أي مرحلة.
- تجنّب `تمدد النطاق (Scope Creep)`! اجعله يعمل، ثم اجعله صحيحاً، ثم اجعله سريعاً!
- تذكّر أنك `مدير نفسك (Managers of One)`: تحدد أهدافك وتنفذها دون الحاجة لتوجيه ثقيل أو متابعة يومية لصيقة.

### المصادر {#31-resources}

- [What Is Agile Project Management? - Businessmap](https://businessmap.io/agile/project-management)
- [Top five causes of scope creep and what to do about them - Project Management Institute](https://www.pmi.org/learning/library/top-five-causes-scope-creep-6675)
- [Leadership - Managers of One - The GitLab Handbook](https://handbook.gitlab.com/handbook/leadership/#managers-of-one)

</SectionAccordion>

<SectionAccordion sectionId="sec-3-2" anchorId="32-code---modularity-and-reusability" title="3.2 البرمجة — النمطية وإعادة الاستخدام" defaultOpen={false}>

## 3.2 البرمجة — النمطية وإعادة الاستخدام {#32-code---modularity-and-reusability}

<img class="img-right" align="right" width="25%" src="/img/topics/code.png"></img>

### الجمهور {#32-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#32-what-you-need-to-know}

- تقسيم الكود إلى وحدات صغيرة مستقلة يحقق فصل الاهتمامات والتغليف والتطوير والاختبار المستقلين.
- وازِن دائماً بين النمطية وتجنب الهندسة المفرطة؛ واستهدف الوضوح والبساطة دائماً لأن `الكود يُقرأ أكثر مما يُكتب`.
- طبّق المبادئ نفسها سواء كتبت سكربت Bash أو لغة برمجة كاملة؛ فقابلية إعادة الاستخدام أسلوب تفكير أساسي لمهندس DevOps.

### المصادر {#32-resources}

- [Taking the Modular Route - DevOps.com](https://devops.com/taking-the-modular-route/)
- [The Zen of Python](https://peps.python.org/pep-0020/)

</SectionAccordion>

<SectionAccordion sectionId="sec-3-3" anchorId="33-code---testing-and-quality-assurance" title="3.3 البرمجة — الاختبار وضمان الجودة" defaultOpen={false}>

## 3.3 البرمجة — الاختبار وضمان الجودة {#33-code---testing-and-quality-assurance}

### الجمهور {#33-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#33-what-you-need-to-know}

- يضمن الاختبار وضمان الجودة (QA) مطابقة البرمجيات للمتطلبات وخلوها قدر الإمكان من العيوب.
- من أبرز أنواع الاختبارات: **Unit Testing** و**Integration Testing** و**End-to-end Testing** و**Acceptance Testing** و**Regression Testing** و**Performance Testing** و**Security Testing** (بالإضافة إلى **A/B Testing** لقرارات تجربة المستخدم والأعمال).

### المصادر {#33-resources}

- [Quality Assurance vs Testing - BrowserStack](https://www.browserstack.com/guide/quality-assurance-vs-testing)
- [DevOps Test Strategy - SmartBear](https://smartbear.com/blog/devops-testing-strategy-best-practices-tools/)

</SectionAccordion>

<SectionAccordion sectionId="sec-3-4" anchorId="34-code---writing-unit-tests" title="3.4 البرمجة — كتابة اختبارات الوحدة" defaultOpen={false}>

## 3.4 البرمجة — كتابة اختبارات الوحدة {#34-code---writing-unit-tests}

### الجمهور {#34-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#34-what-you-need-to-know}

- تركز اختبارات الوحدة على التحقق من كل دالة أو مكون بمعزل عن البقية، وغالباً ما تكون أفضل مدخل لفهم أي كود جديد.
- استعمل إطار اختبار متخصصاً، واستهدف تغطية عملية دون هوس بنسبة 100% شكلية، وأبقِ كود الاختبار نفسه بسيطاً وواضحاً.

### المصادر {#34-resources}

- [Unit Testing: Principles, Benefits & 6 Quick Best Practices - Codefresh](https://codefresh.io/learn/unit-testing/)
- [Unit Testing and Coding: Why Testable Code Matters](https://www.toptal.com/qa/how-to-write-testable-code-and-why-it-matters)

</SectionAccordion>

<SectionAccordion sectionId="sec-3-5" anchorId="35-containers---docker-best-practices" title="3.5 الحاويات — أفضل ممارسات Docker" defaultOpen={false}>

## 3.5 الحاويات — أفضل ممارسات Docker {#35-containers---docker-best-practices}

<img class="img-right" align="right" width="25%" src="/img/topics/containers.png"></img>

### الجمهور {#35-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#35-what-you-need-to-know}

- بعد الأساسيات في الوحدة 2، طبّق أفضل ممارسات بناء وتشغيل الحاويات بمساعدة أدوات فحص مثل [Hadolint](https://github.com/hadolint/hadolint).
- تغطي الممارسات المحاور: العامة، الخاصة باللغة، الأمن، ملف الحاوية، صورة الحاوية، ووقت التشغيل.

### المصادر {#35-resources}

- [Dockerfile building best practices - Docker Docs](https://docs.docker.com/build/building/best-practices/)
- [Docker Best Practices Workshop - Ahmed AbouZaid](https://tech.aabouzaid.com/2021/09/docker-best-practices-workshop-presentation.html)

</SectionAccordion>

<SectionAccordion sectionId="sec-3-6" anchorId="36-continuous-integration---introduction-and-solutions-in-the-market" title="3.6 التكامل المستمر — مقدمة والحلول في السوق" defaultOpen={false}>

## 3.6 التكامل المستمر — مقدمة والحلول في السوق {#36-continuous-integration---introduction-and-solutions-in-the-market}

<img class="img-right" align="right" width="25%" src="/img/topics/continuous-integration.png"></img>

### الجمهور {#36-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#36-what-you-need-to-know}

- `التكامل المستمر (CI)` ممارسة دمج التغييرات دورياً في مستودع مشترك مع تشغيل بناء واختبار آلي لكل دمج لكشف الأخطاء مبكراً.
- توجد أنظمة مثل Jenkins وGitHub Actions وGitLab CI؛ المهم فهم المبادئ، و**لا تبدأ بـ Jenkins** بل ابدأ بمنصة واضحة مثل GitHub Actions.

### المصادر {#36-resources}

- [The fundamentals of continuous integration in DevOps - GitHub](https://github.com/resources/articles/devops/continuous-integration)
- [What is continuous integration? - Atlassian](https://www.atlassian.com/continuous-delivery/continuous-integration)
- [7 CI/CD Concepts You Must Know - Codefresh](https://codefresh.io/learn/ci-cd/7-ci-cd-concepts-you-must-know/)

</SectionAccordion>

<SectionAccordion sectionId="sec-3-7" anchorId="37-continuous-integration---github-actions-essentials" title="3.7 التكامل المستمر — أساسيات GitHub Actions" defaultOpen={false}>

## 3.7 التكامل المستمر — أساسيات GitHub Actions {#37-continuous-integration---github-actions-essentials}

### الجمهور {#37-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#37-what-you-need-to-know}

- المفاهيم الأساسية في GitHub Actions:
  - **Workflows:** ملفات YAML الرئيسية لأتمتة البناء والاختبار والنشر.
  - **Jobs:** مجموعة خطوات تنفذ على نفس الآلة (متوازية افتراضياً أو متسلسلة عبر الاعتماديات).
  - **Steps:** المهام الفردية المتسلسلة داخل الـ Job.
  - **Actions:** وحدات قابلة لإعادة الاستخدام من [GitHub Marketplace](https://github.com/marketplace?type=actions).
  - **Runners:** الخوادم التي تشغل سير العمل.

### المصادر {#37-resources}

- [Quickstart for GitHub Actions - GitHub Docs](https://docs.github.com/en/actions/quickstart)
- [How to build a CI/CD pipeline with GitHub Actions in four simple steps - GitHub Blog](https://github.blog/2022-02-02-build-ci-cd-pipeline-github-actions-four-steps/)

</SectionAccordion>

<SectionAccordion sectionId="sec-3-8" anchorId="38-continuous-integration---pipelines-and-quality-gates" title="3.8 التكامل المستمر — خطوط الأنابيب وبوابات الجودة" defaultOpen={false}>

## 3.8 التكامل المستمر — خطوط الأنابيب وبوابات الجودة {#38-continuous-integration---pipelines-and-quality-gates}

### الجمهور {#38-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#38-what-you-need-to-know}

- تُبنى بوابات الجودة في CI لضمان اجتياز أي تغيير (كود أو سكربت أو IaC) لمعايير التدقيق والأسلوب والأمن والبناء قبل الدمج.
- استخدم منصة CI **كمشغّل فقط (just as a runner)** بحيث يمكن تشغيل كل فحوصاتها محلياً عبر `Make` أو [Task](https://taskfile.dev/)، وشغّل الفحوصات السريعة محلياً قبل الدفع عبر [pre-commit](https://pre-commit.com/).

### المصادر {#38-resources}

- [The Importance of Pipeline Quality Gates and How to Implement Them - InfoQ](https://www.infoq.com/articles/pipeline-quality-gates/)

</SectionAccordion>

<ModuleGateSection
  kind="quiz"
  gateId="quiz-m3"
  anchorId="quiz"
  title="اختبار الوحدة 3"
  subtitle="أكمل واجتز اختبار الوحدة بعد إنهاء جميع الأقسام الرسمية (3.1–3.8)."
>

## اختبار الوحدة 3 {#quiz}

<Quiz data={QuizData}/>

</ModuleGateSection>

<ModuleGateSection
  kind="interview"
  gateId="interview-m3"
  anchorId="interview-questions"
  title="أسئلة المقابلة"
  subtitle="راجع وتدرّب على جميع أسئلة المقابلة الرسمية بعد اجتياز اختبار الوحدة."
>

## أسئلة المقابلة {#interview-questions}

راجع أسئلة المقابلة المرتبطة بـ [الوحدة 3](../../interview/common-questions#module-3).

</ModuleGateSection>

<ModuleGateSection
  kind="hivebox"
  gateId="hivebox-phase-3"
  anchorId="hands-on"
  title="التطبيق العملي — HiveBox المرحلة 3"
  subtitle="يتطلب تأكيداً صريحاً مع أدلة المشروع ومراجعته — ولا يُغلق تلقائياً من قضايا أو مهام GitHub."
>

## التطبيق العملي — HiveBox المرحلة 3 {#hands-on}

اتبع التعليمات في [مشروع HiveBox المرحلة 3](../../projects/hivebox#phase-3).

</ModuleGateSection>

<SupportingActivitiesDrawer moduleNum={3} title="أنشطة وامتدادات SRE Dev الداعمة للوحدة 3">

## امتداد SRE Dev — موثوقية API، بوابات أمن CI المنفصلة وسجلات ADR {#sre-dev-module-03}

<p><SourceBadge type="extension" /> <TrackBadge track="Track B: SRE Dev Extension" /> <StatusBadge status="Not Started" /></p>

> **المتطلبات المسبقة وضبط المسار:** **المتطلبات المسبقة:** `الوحدة 2 + HiveBox المرحلة 2 + إغلاق بوابة Gate R0.` تبقى الأقسام `3.1–3.8` دون مساس كـ **المسار أ (الخارطة الأصلية)**. يحدد هذا الامتداد معيار **المسار ب** باستخدام **أداة واحدة مختارة لكل خانة** لمنع تضخم الأدوات والإعداد لبوابة **Gate R1 (`مهندس DevOps مبتدئ` / `مهندس دعم البناء والإصدار`)**.

### أ. عمق مهارات الوحدة 3 (`L1–L6`) والحزمة التقنية المختارة {#a-module-3-skill-depth-l1l6--chosen-stack}

| القدرة / الموضوع | المسار | العمق (`L1–L6`) | الأداة المختارة والمبرر | التحقق المطلوب |
| --- | --- | --- | --- | --- |
| **عقود REST API والأمن (`AuthZ/429/Idempotency`)** | المسار أ + ب | <DepthBadge depth="Hands-on" /> *(L3)* | **`FastAPI`** — مخططات OpenAPI، **AuthN مقابل AuthZ**، **Idempotency** (`مفاهيمي`)، ومعالجة **`429` Rate Limit / Backoff** | `/version` و`/temperature` + اختبارات `401/403` و`429` |
| **مقدمة قواعد البيانات (`SQL/NoSQL`) ومحاكاة الفشل** | المسار ب | <DepthBadge depth="Hands-on" /> *(L3–L4)* | **`pytest` + محاكاة HTTP/DB** + أساس مفاهيمي لـ **SQL (`PostgreSQL` ACID) مقابل NoSQL (`Valkey`)** قبل M5 | مصفوفة اختبارات نجاح + فشل في CI + ملاحظة ADR |
| **التدقيق، كاش CI ونظافة Dockerfile** | المسار أ + ب | <DepthBadge depth="Hands-on" /> *(L3)* | **`Ruff` + `Hadolint`** + **تخزين مؤقت آمن لـ CI** (`pip` / Buildx) + `Jenkinsfile` (`إلمام`) | رمز خروج `0` على مهمة تدقيق وبناء سريعة |
| **فحص الأسرار والثغرات CVEs** | المسار ب | <DepthBadge depth="Hands-on" /> *(L3–L4)* | **`gitleaks` + `Trivy (fs & image)`** *(فاحص ثغرات موحد دون تكديس أدوات متكررة)* | رفع المخرجات + تدريبات فشل وإصلاح |
| **توثيق القرارات الخفيف (ADRs)** | المسار ب | <DepthBadge depth="Hands-on" /> *(L3–L4)* | **Markdown ADRs (`docs/adr/`)** — `Context -> Options -> Decision -> Risks` | `ADR #1` (الحداثة/الإطار) و`ADR #2` (بوابات CI) |
| **وكلاء البرمجة والاختبار بالذكاء الاصطناعي** | المسار ب | <DepthBadge depth="Awareness" /> *(L1–L2)* | استخدام AI لمسودات الاختبارات ومراجعة الفروقات **فوق بوابات CI الحتمية فقط** | فرق PR موقع يظهر التحقق البشري |

### ب. بوابات أمن CI المنفصلة (`gitleaks` مقابل `Trivy`) {#b-separated-ci-security-gates-gitleaks-vs-trivy}

| بوابة CI | الأداة | نطاق الفحص الدقيق | معيار الفشل |
| --- | --- | --- | --- |
| **بوابة الأسرار** | **`gitleaks`** | تاريخ Git، فروقات PR، والملفات المتتبعة | **فشل صارم عند `>= 1` سر غير معتمد** (يوجب تدوير المفتاح وإزالته) |
| **بوابة الاعتماديات / FS** | **`Trivy` (`trivy fs`)** | `requirements.txt` / `pyproject.toml` ونظام الملفات | فشل (`exit-code 1`) على ثغرات **`CRITICAL` القابلة للإصلاح** |
| **بوابة صورة الحاوية** | **`Trivy` (`trivy image`)** | صورة Docker المبنية كاملة قبل الدفع | فشل (`exit-code 1`) على ثغرات **`CRITICAL`** + التحقق من `non-root` |

### ج. معايرة HiveBox المرحلة 3 وقاعدة `CI -> GitOps/MLOps` وبوابة Gate R1 {#c-hivebox-phase-3-calibration-ci---gitopsmlops-rule--evidence-gate-r1}
- **بوابة الاعتماديات أولاً (`CI/CD قبل GitOps وMLOps`):** إتقان بوابات الاختبار والكاش والتدقيق والأمن الحتمية في الوحدة 3 إلزامي قبل مفاهيم GitOps (`M6`) أو MLOps.
- استبدال افتراض فشل الساعة الواحدة الصلب بحد قابل للتهيئة (`FRESHNESS_MAX_AGE_SECONDS`) وبيانات `freshness_status: fresh | stale` صريحة في `/temperature`.
- التحقق من **Gate R1** (`Execute + Explain + Troubleshoot`) عبر اختبارات المحاكاة الفاشلة وحظر الأسرار/الثغرات وسجلي `ADR #1–#2` لفتح التقديم لوظائف **`Junior DevOps Engineer`** (`ATS CV v1.0`) عبر [الجاهزية الوظيفية](/sre-dev/career-readiness) قبل الترقية إلى [الوحدة 4](/foundations/module-04).

</SupportingActivitiesDrawer>
