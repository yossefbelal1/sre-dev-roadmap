---
title: "الوحدة 1: مرحباً بك في عالم DevOps"
sidebar_label: "1. مرحباً بك في عالم DevOps"
description: "مقدمة في نموذج DevOps ومجالات التركيز، والعلاقة بين DevOps وDevSecOps وAgile في ضوء دورة حياة تطوير البرمجيات SDLC، والمرحلة الأولى من مشروع HiveBox."
image: /img/devops-methodology-pillars-preview.png
toc_max_heading_level: 2
tags:
  - Agile
  - DevOps Methodology
  - DevOps Pillars
  - DevOps Roles
  - DevOps Topologies
  - DevSecOps
  - Shift-Left
  - Software Development Life Cycle
  - Software Production
  - T-Shaped Skills
keywords:
  - Agile
  - DevOps Methodology
  - DevOps Pillars
  - DevOps Roles
  - DevOps Topologies
  - DevSecOps
  - Shift-Left
  - Software Development Life Cycle
  - Software Production
  - T-Shaped Skills
---

import {TargetAudience} from '@site/src/components/Audience';
import ModuleHeader from '@site/src/components/ModuleHeader';
import Quiz from '@site/src/components/Quiz';
import QuizData from '@site/docs/foundations/module-01/module-01-quiz.json';
import {SourceBadge, StatusBadge} from '@site/src/components/SreDev/Badges';
import {AiSdlcGateDiagram} from '@site/src/components/SreDev/Diagrams';
import {
  ModuleGateSection,
  ModuleOverviewPanel,
  SectionAccordion,
  SupportingActivitiesDrawer,
} from '@site/src/components/Roadmap/ModuleExperience';

<ModuleHeader />

<p align="center">
  <img class="module-overview-image" alt="نظرة عامة على الوحدة" border="0"
    src={require('@site/docs/foundations/module-01/module-01-overview.png').default} />
</p>

## نظرة عامة على الوحدة {#module-overview}

<ModuleOverviewPanel
  moduleNum={1}
  focusAreasText="إنتاج البرمجيات (50%)، منهجية DevOps (50%)"
  objectives={["مقدمة في نموذج DevOps ومجالات التركيز الرئيسية.", "فهم العلاقة بين DevOps وDevSecOps وAgile عبر دورة SDLC.", "تنفيذ المرحلة الأولى من المشروع العملي التدريجي HiveBox."]}
/>

<SectionAccordion sectionId="sec-1-1" anchorId="11-foreword---what-and-why-devops" title="1.1 تقديم — ما هو DevOps ولماذا؟" defaultOpen={false}>

## 1.1 تقديم — ما هو DevOps ولماذا؟ {#11-foreword---what-and-why-devops}

<img title="ركائز منهجية DevOps" alt="DevOps Methodology Pillars" class="img-right" align="right" width="40%" src="/img/devops-methodology-pillars.png"></img>

منهجية DevOps هي مجموعة من `الممارسات (Practices)` و`الأدوات (Tools)` و`الثقافة (Culture)` والأهم `العقلية (Mindset)` التي تهدف إلى تحسين التعاون والتواصل بين فرق تطوير البرمجيات (Dev) والتشغيل (Ops)، وتفكيك الصوامع التشغيلية التقليدية عبر ثقافة تعاونية مؤتمتة ومستدامة ترفع كفاءة دورة حياة تطوير البرمجيات كاملة.

باختصار، يعزز تبني DevOps التعاون بين الفرق، ويسرّع حلقات التغذية الراجعة، ويضمن وصولاً أسرع للسوق، وجودة واستقراراً أعلى، وكفاءة أفضل في التكلفة، والأهم مواءمة الأهداف التقنية مع أهداف الأعمال.

### الجمهور {#11-audience}

<TargetAudience roles={['devops', 'software', 'all']} />

### ما تحتاج معرفته {#11-what-you-need-to-know}

- قديماً كانت دورة حياة تطوير البرمجيات خطية: يكتب المطورون الكود ثم يرسلونها لمسؤولي الأنظمة لتشغيلها.
- وغالباً لا يعمل الكود كما هو متوقع، فتبدأ حلقة `رمي الكود عبر السياج (throwing code over the fence)` وتبادل اللوم بين التطوير والتشغيل.
- من هنا ظهرت الحاجة لعملية يعمل فيها فريقا Dev وOps معاً منذ المراحل المبكرة.
- تذكّر أن لـ DevOps [تطبيقات وطوبولوجيات متعددة](https://web.devopstopologies.com/)، ولهذا يصعب أحياناً فهم المسمى الوظيفي في إعلانات الشركات.
- وأخيراً، DevOps لا يعني أن يقوم المطور بعمل التشغيل أو العكس، بل هو `تحول جذري في طريقة التفكير (paradigm shift)`.

:::tip
قد تبدو بعض مواضيع هذه الوحدة جديدة أو نظرية، لكن لا تقلق! واصل القراءة وستراها مطبقة عملياً عبر وحدات الخارطة.
:::

### المصادر {#11-resources}

- [What is DevOps? - GitLab](https://about.gitlab.com/topics/devops/): نقطة بداية جيدة لنظرة عامة على الجوانب التقنية لـ DevOps.
- [State of DevOps Report 2023](https://services.google.com/fh/files/misc/2023_final_report_sodr.pdf): تقرير DORA المفصل حول أداء الفرق والمؤسسات في الواقع.
- [DevOps is not just a culture, and it is also a role - Ahmed AbouZaid](https://tech.aabouzaid.com/2020/05/devops-is-not-just-a-culture-and-it-is-also-a-role.html): مقال يشرح لماذا أصبحت مقولة «DevOps ثقافة لا دور» غير دقيقة في الواقع العملي.

</SectionAccordion>

<SectionAccordion sectionId="sec-1-2" anchorId="12-software-production---software-development-life-cycle" title="1.2 إنتاج البرمجيات — دورة حياة تطوير البرمجيات SDLC" defaultOpen={false}>

## 1.2 إنتاج البرمجيات — دورة حياة تطوير البرمجيات SDLC {#12-software-production---software-development-life-cycle}

<img class="img-right" align="right" width="25%" src="/img/topics/software-production.png"></img>

دورة حياة تطوير البرمجيات (SDLC) هي مجموعة المراحل التي توجه بناء البرمجيات من التخطيط والتصميم والتطوير والاختبار والنشر حتى الصيانة.

### الجمهور {#12-audience}

<TargetAudience roles={['devops', 'software', 'all']} />

### ما تحتاج معرفته {#12-what-you-need-to-know}

- من أشهر محركات إنتاج البرمجيات «المثلث الحديدي» أو «القيد الثلاثي»: `الوقت (Time)` و`النطاق (Scope)` و`التكلفة (Cost)`.
- توجد نماذج SDLC متعددة مثل Waterfall وAgile وSpiral والنماذج التكرارية؛ قديماً ساد نموذج الشلال الخطي، واليوم يهيمن Agile القائم على التكرار والمرونة.
- ورغم اختلاف النماذج، تشترك جميعها في المراحل الجوهرية: التخطيط، التصميم، التطوير، الاختبار، النشر، والصيانة.
- كمهندس DevOps تحتاج إلى فهم نماذج SDLC لتتمكن من تحسين العملية استباقياً منذ البداية (proactive لا reactive)، مع معرفة أساسية بإدارة مشاريع البرمجيات وخاصة Agile.

### المصادر {#12-resources}

- [The Software Development Life Cycle (SDLC) - The Product Manager](https://theproductmanager.com/topics/software-development-life-cycle/): مرجع ممتاز يغطي المراحل والنماذج الشائعة لـ SDLC.
- [Introduction to Software Product Management - Coursera](https://www.coursera.org/learn/introduction-to-software-product-management?specialization=product-management): مساق يغطي أساسيات إنتاج البرمجيات.

</SectionAccordion>

<SectionAccordion sectionId="sec-1-3" anchorId="13-software-production---agile-software-development" title="1.3 إنتاج البرمجيات — تطوير البرمجيات الرشيق Agile" defaultOpen={false}>

## 1.3 إنتاج البرمجيات — تطوير البرمجيات الرشيق Agile {#13-software-production---agile-software-development}

<p align="center">
  <img class="section-cover-image" title="أنواع نماذج الجودة" alt="Shif-Left and Shfit-Right Quality Models" border="0" width="90%" src="/img/quality-models.png"/>
</p>

### الجمهور {#13-audience}

<TargetAudience roles={['devops', 'software', 'all']} />

### ما تحتاج معرفته {#13-what-you-need-to-know}

- منهجيات Agile هي الأكثر شيوعاً في إنتاج البرمجيات الحديث، لكن تذكّر أنه لا يوجد حل سحري يناسب كل الحالات.
- جوهر Agile هو `التكرارية (iterative)` أي العمل على مراحل متدرجة بدلاً من الخطية.
- من أشهر أطره Scrum وKanban وXP و[Scrumban](https://teamhood.com/agile-resources/what-is-scrumban/).
- الأهم هو تقسيم العمل إلى أجزاء صغيرة مع تجنب [تمدد النطاق Scope Creep](https://www.pmi.org/learning/library/top-five-causes-scope-creep-6675)! باختصار: **Make it work, then make it right, then make it fast!**
- **Shift-Left وShift-Right** نموذجان متكاملان للجودة، لا متناقضان:
  - **Shift-Left:** الكشف المبكر ومنع المشكلات عبر الاختبارات وفحوصات الجودة المستمرة قبل الوصول للإنتاج.
  - **Shift-Right:** الأنشطة اللاحقة بعد النشر للإنتاج مثل اختبارات A/B وفحوصات أمان وقت التشغيل.

### المصادر {#13-resources}

- [What Is Agile Product Management - The Product Manager](https://theproductmanager.com/topics/agile-product-management/)
- [Software Processes and Agile Practices - Coursera](https://www.coursera.org/learn/software-processes-and-agile-practices?specialization=product-management)
- [Is the Agile Manifesto still a thing? - Atlassian](https://www.atlassian.com/agile/manifesto)
- [Shift left vs Shift right: When to use which? - BrowserStack](https://www.browserstack.com/guide/shift-left-vs-shift-right)

</SectionAccordion>

<SectionAccordion sectionId="sec-1-4" anchorId="14-software-production---change-management-and-golden-triangle" title="1.4 إنتاج البرمجيات — إدارة التغيير والمثلث الذهبي" defaultOpen={false}>

## 1.4 إنتاج البرمجيات — إدارة التغيير والمثلث الذهبي {#14-software-production---change-management-and-golden-triangle}

### الجمهور {#14-audience}

<TargetAudience roles={['devops', 'software', 'all']} />

### ما تحتاج معرفته {#14-what-you-need-to-know}

<img title="المثلث الذهبي" alt="Golden Triangle" class="img-right" align="right" width="40%" src="/img/golden-triangle-ppt.png"></img>

- إنتاج البرمجيات يدور حول «التغيير» (`Change Management`): متى وأين ولماذا.
- كل ميزة جديدة يضيفها المطورون تحمل مخاطرة يجب حسابها وتخفيفها.
- تمس التغييرات ثلاثة عناصر رئيسية في أي مؤسسة: `الأشخاص والعمليات والتقنية (People, Process, Technology)`؛ فـ DevOps ليس تقنية فقط!
- يصاحب أي تغيير تراجع مؤقت في الأداء يُعرف بمنحنى `J-Curve`.
- تساعد عقلية MVP (Minimum Viable Product) في إدارة وتقليص مخاطر التغيير.

### المصادر {#14-resources}

- [Everything You Need to Know about the People, Process, Technology Framework - Smartsheet](https://www.smartsheet.com/content/people-process-technology)
- [10 tips for effective change management in Agile - TechTarget](https://www.techtarget.com/searchsoftwarequality/tip/Six-tips-for-successful-change-management-in-an-Agile-environment)
- [DevOps, J-Curve, and change management - Ahmed AbouZaid](https://tech.aabouzaid.com/2019/05/devops-and-change-management-agile.html)

</SectionAccordion>

<SectionAccordion sectionId="sec-1-5" anchorId="15-devops-methodology---devops-and-devsecops-core-pillars" title="1.5 منهجية DevOps — ركائز DevOps وDevSecOps الأساسية" defaultOpen={false}>

## 1.5 منهجية DevOps — ركائز DevOps وDevSecOps الأساسية {#15-devops-methodology---devops-and-devsecops-core-pillars}

<img class="img-right" align="right" width="25%" src="/img/topics/devops-methodology.png"></img>

### الجمهور {#15-audience}

<TargetAudience roles={['devops', 'software', 'all']} />

### ما تحتاج معرفته {#15-what-you-need-to-know}

- DevOps منهجية هدفها النهائي تحسين إنتاج البرمجيات، ولها تطبيقات متنوعة.
- **ركائز DevOps الأساسية:**
  - **الممارسات (Practices):** SCM، IaC، CI/CD، مراجعة الأقران إلخ.
  - **الأدوات (Tools):** أدوات حديثة مثل Git وJenkins وKubernetes إلخ.
  - **الثقافة (Culture):** وضوح أهداف DevOps على مستوى المؤسسة أو القسم.
  - **العقلية (Mindset):** التركيز على الحلول وإصلاح المشكلات الصحيحة ومنع التغييرات غير المتتبعة وتجنب البطولات الفردية.
- **مبادئ DevOps الأساسية:** أتمتة SDLC (الأتمتة وسيلة لا غاية)، التعاون والتواصل، التحسين المستمر وتقليل الهدر بأسلوب MVP، والتركيز على احتياجات المستخدم بحلقات تغذية راجعة قصيرة.
- أما `DevSecOps`: فأمن سلسلة التوريد البرمجية لم يعد رفاهية، وفي هذه الخارطة نعامل DevOps باعتبار الأمن مدمجاً افتراضياً (`Security by default`).

### المصادر {#15-resources}

- [What is DevOps? - GitLab](https://about.gitlab.com/topics/devops/)
- [DevOps is not just a culture, and it is also a role - Ahmed AbouZaid](https://tech.aabouzaid.com/2020/05/devops-is-not-just-a-culture-and-it-is-also-a-role.html)
- [About Open Source Security Foundation - OpenSSF](https://openssf.org/about/)

</SectionAccordion>

<SectionAccordion sectionId="sec-1-6" anchorId="16-devops-methodology---devops-cloud-platform-engineer-and-sre" title="1.6 منهجية DevOps — أدوار DevOps وCloud وPlatform وSRE" defaultOpen={false}>

## 1.6 منهجية DevOps — أدوار DevOps وCloud وPlatform وSRE {#16-devops-methodology---devops-cloud-platform-engineer-and-sre}

<p align="center">
  <img class="section-cover-image" title="تطبيقات DevOps" alt="DevOps Implementations" border="0" width="90%" src="/img/devops-implementations.png"/>
</p>

### الجمهور {#16-audience}

<TargetAudience roles={['devops', 'software', 'all']} />

### ما تحتاج معرفته {#16-what-you-need-to-know}

- قد لا يكون مسمى «DevOps Engineer» هو الأدق دائماً لاختلاف تطبيقاته بين الشركات، لكن الأدوار المرتبطة تشترك في **90% على الأقل** من المهارات:
  - **DevOps Engineer:** تحسين عملية تطوير البرمجيات وإصدارها (التركيز: عملية الإصدار).
  - **Site Reliability Engineer (SRE):** ضمان موثوقية وتوفر وأداء الأنظمة (التركيز: جودة الخدمة).
  - **Cloud Engineer:** تصميم وتنفيذ وإدارة البنية التحتية والخدمات السحابية (التركيز: إدارة البنية الحديثة).
  - **Platform Engineer:** بناء وصيانة المنصات التي تدعم تطوير ونشر التطبيقات (التركيز: الأدوات والتجريدات).
- لا تعتمد على المسمى الوظيفي وحده بل على الوصف الفعلي للوظيفة.

### المصادر {#16-resources}

- [DevOps Topologies - DevOps Types and Anti-Types](https://web.devopstopologies.com/)
- [The Site Reliability Workbook - How SRE Relates to DevOps - Google](https://sre.google/workbook/how-sre-relates/)
- [What is platform engineering? - Platform Engineering](https://platformengineering.org/blog/what-is-platform-engineering)

</SectionAccordion>

<SectionAccordion sectionId="sec-1-7" anchorId="17-devops-methodology---t-shaped-skills-devops-engineer" title="1.7 منهجية DevOps — مهارات T-Shaped لمهندس DevOps" defaultOpen={false}>

## 1.7 منهجية DevOps — مهارات T-Shaped لمهندس DevOps {#17-devops-methodology---t-shaped-skills-devops-engineer}

<p align="center">
  <img class="section-cover-image" title="أشكال مجموعات المهارات" alt="Skill Set Shapes" border="0" width="90%" src="/img/skill-set-shapes.png"/>
</p>

### الجمهور {#17-audience}

<TargetAudience roles={['devops', 'software', 'all']} />

### ما تحتاج معرفته {#17-what-you-need-to-know}

- تعني مهارات `T-shaped` الجمع بين اتساع المعرفة عبر مجالات متعددة (الخط الأفقي) وعمق الخبرة في مجال محدد (الساق العمودية) — أي الجمع بين `المتخصص` و`العام`!
- يساعدك ذلك على العمل في شركات ذات أنماط DevOps مختلفة والتكيف مع التحديات الجديدة.
- مع تطور مسارك بعد سنوات قليلة يمكنك تطوير سيقان عمودية إضافية (`Pi-Shaped`).
- باختصار، استهدف التعرض لممارسات DevOps المتنوعة دون الغرق المبكر في كل أداة، مع التعمق في بعضها حسب سوقك المستهدف بأسلوب MVP!

### المصادر {#17-resources}

- [Why T-Shaped Professionals Are Desirable – DevOps Agile Skills Association](https://www.devopsagileskills.org/blog/why-t-shaped-professionals-are-desirable/)
- [3 Ways T-Shaped Skills are Important in DevOps Teams - EXIN](https://www.exin.com/article/devops-the-next-generation-3-ways-t-shaped-skills-are-important-in-devops-teams/)
- [T-shaped skills profiles and the human factor - McKinsey & Company](https://www.mckinsey.com/capabilities/operations/our-insights/operations-blog/ops-40-the-human-factor-a-class-size-of-1)

</SectionAccordion>

<ModuleGateSection
  kind="quiz"
  gateId="quiz-m1"
  anchorId="quiz"
  title="اختبار الوحدة 1"
  subtitle="أكمل واجتز اختبار الوحدة بعد إنهاء جميع الأقسام الرسمية (1.1–1.7)."
>

## اختبار الوحدة 1 {#quiz}

<Quiz data={QuizData}/>

</ModuleGateSection>

<ModuleGateSection
  kind="interview"
  gateId="interview-m1"
  anchorId="interview-questions"
  title="أسئلة المقابلة"
  subtitle="راجع وتدرّب على جميع أسئلة المقابلة الرسمية بعد اجتياز اختبار الوحدة."
>

## أسئلة المقابلة {#interview-questions}

راجع أسئلة المقابلة المرتبطة بـ [الوحدة 1](../../interview/common-questions#module-1).

</ModuleGateSection>

<ModuleGateSection
  kind="hivebox"
  gateId="hivebox-phase-1"
  anchorId="hands-on"
  title="التطبيق العملي — HiveBox المرحلة 1"
  subtitle="يتطلب تأكيداً صريحاً مع أدلة المشروع ومراجعته — ولا يُغلق تلقائياً من قضايا أو مهام GitHub."
>

## التطبيق العملي — HiveBox المرحلة 1 {#hands-on}

اتبع التعليمات في [مشروع HiveBox المرحلة 1](../../projects/hivebox#phase-1).

</ModuleGateSection>

<SupportingActivitiesDrawer moduleNum={1} title="أنشطة وامتدادات SRE Dev الداعمة للوحدة 1">

## امتداد SRE Dev — أسس عصر الذكاء الاصطناعي ومراجعة الدراسة {#sre-dev-module-01}

<p><SourceBadge type="extension" /> <StatusBadge status="Needs Review" /></p>

> **المتطلبات المسبقة وفصل المسارين:** **المتطلبات المسبقة:** `لا شيء` (مرحلة البداية الأساسية — فضول تقني أساسي فقط). تبقى الأقسام الرسمية `1.1–1.7` والاختبار وHiveBox المرحلة 1 محفوظة حرفياً كـ **`المسار أ (الخارطة الأصلية)`**. أما بوابة AI في SDLC ونقد المقتطفات أدناه فتنتمي إلى **`المسار ب (امتداد SRE Dev)`**.

**النطاق والمبرر:** يحافظ على تسلسل الوحدة 1 الرسمي مع إضافة عدسة إنتاج البرمجيات في عصر الذكاء الاصطناعي لربط أساسيات DevOps مباشرةً بالهندسة الحديثة والمساءلة التشغيلية دون إدخال رياضيات ML أو CUDA أو عناقيد GPU هنا.

### 1. أساسيات إنتاج البرمجيات في عصر الذكاء الاصطناعي {#1-ai-era-software-production-essentials}
- **الذكاء الاصطناعي في SDLC:** فهم مواضع مساعدة الذكاء الاصطناعي (التخطيط، مسودات الكود، الاختبارات، تلخيص السجلات، التوثيق) ومواضع إلزامية الهندسة الحتمية.
- **الأتمتة الحتمية مقابل المخرجات الاحتمالية:** السكربتات وفحوصات CI واختبارات الوحدة حتمية (نفس المدخل ← نفس المخرج)، بينما النماذج احتمالية وقد تولّد أخطاء خفية أو إعدادات غير آمنة أو أعلاماً وهمية.
- **الحكم الهندسي وبوابات الموافقة البشرية:** يظل المهندس مسؤولاً عن المتطلبات والقيود والصلاحيات واختبار النجاح والفشل وشرح سبب عمل التغيير.
- **بروتوكول المراجعة البشرية:** لا تعامل أي سكربت أو ملف تهيئة مولد بالذكاء الاصطناعي كحقيقة موثقة قبل مراجعته سطراً بسطر والتحقق منه محلياً.
- **النموذج الذهني لطلبات الويب والعميل (`مفاهيمي`):** فهم كيفية وصول طلبات المتصفح وطرق HTTP ورموز الحالة وترويسات CORS وJSON إلى الخادم.
- **خريطة الاعتماديات 2027 (`المسار ب`):** تعلّم المتطلبات قبل الأدوات (`Linux -> Containers -> K8s`, `APIs -> Cloud`, `Nginx -> Load Balancing`, `System Design -> Cloud`, `Manual -> Terraform`, `CI/CD -> GitOps & MLOps`, `Monitoring -> AIOps`, `LLM -> Agents`) — [مصفوفة الكفاءات التسع الكاملة](/sre-dev/engineering-standards#dependency-sequence).

<AiSdlcGateDiagram />

### 2. خط الأساس الموثق والفصل الصريح بين الوحدة 1 وHiveBox المرحلة 1 (`2026-12-12`) {#2-documented-baseline--explicit-module-1--hivebox-phase-1-separation-2026-12-12}

- **الوحدة 1 الخارطة الأصلية (`1.1–1.7`، الاختبار، أسئلة المقابلة، المختبر، HiveBox المرحلة 1):** مغلقة بحالة **`Completed`** (`100%` من الأقسام الرسمية). ويبقى **المسار ب (`SRE Dev Extension 1.1`)** بحالة **`Needs Review`** بشكل مستقل دون حجب الوحدة 1 الأصلية.
- **HiveBox المرحلة 1 (فحص حوكمة المستودع المستقل):** إعداد المستودع (`yossefbelal1/Hivebox`) و`README.md` و`TODO.md` ولوحة Kanban وحماية `main` وPRs `#25/#27` و3 معرفات senseBox مكتملة وظيفياً؛ ولا تزال بيانات GitHub تُبلغ `fork: false` كملاحظة حوكمة منفصلة (`Needs Review`) تحت [HiveBox المرحلة 1](../../projects/hivebox#phase-1).

### 3. فصل مسارات الوحدة 1 والعمق (`L1–L6`) وتدريبات الفشل والجاهزية {#3-module-1-track-separation-depth-l1l6-failure-drills--employability}

| الموضوع / الممارسة | تصنيف المسار | العمق (`L1–L6`) | المختبرات / تدريبات الفشل وأدلة الإتقان |
| --- | --- | --- | --- |
| **دراسة 1.1–1.7 والاختبار وأسئلة المقابلة** | المسار أ (الخارطة الأصلية) | `L1–L2` (`Understand`) | `Completed` — الاختبار النهائي (`20/20`)، مراجعة الأقسام 1.1–1.7، وإغلاق [أسئلة مقابلة الوحدة 1](../../interview/common-questions#module-1) |
| **إعداد HiveBox المرحلة 1 ولوحة Kanban** | المسار أ (الخارطة الأصلية) | `L2` (`Working Knowledge`) | `Completed` وظيفياً؛ وملاحظة الحوكمة المنفصلة (`fork: false`) تبقى `Needs Review` |
| **امتداد AI-Era SDLC ومختبر مراجعة المقتطفات** | المسار ب (امتداد SRE Dev) | `L1–L2` (`Understand`) | `lab-m1` (`Completed`)؛ و`ext-1-1` يبقى `Needs Review` بانتظار التقييم التكيفي |

### معيار القبول ومخرج الجاهزية الوظيفية {#acceptance-check--employability-outcome}
1. اشرح تغييراً برمجياً واحداً من طلب المستخدم حتى التشغيل الإنتاجي، محدداً مخاطر الفشل وإشارات التغذية الراجعة ومواضع الموافقة البشرية الإلزامية.
2. أنجز مراجعة قصيرة لمقتطف سكربت أو تهيئة مولد بالذكاء الاصطناعي واكشف افتراضاته ومسارات فشله وصلاحياته.
3. راجع [أسئلة مقابلة الوحدة 1](../../interview/common-questions#module-1) وتفقد [لوحة SRE Dev](/sre-dev).
4. **مخرج الجاهزية (`ما قبل Gate R0`):** يؤسس لمفاهيم SDLC وDevSecOps والمراجعة الآمنة اللازمة لدخول [الوحدة 2](/foundations/module-02) والتأهل نحو **`Gate R0`** بعد إتمام إثباتات الوحدة 2.

</SupportingActivitiesDrawer>
