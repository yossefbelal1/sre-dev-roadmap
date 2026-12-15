---
title: "المعايير الهندسية ونظام التعلم"
sidebar_label: "المعايير الهندسية"
sidebar_position: 3
description: "مستويات نضج القدرات، قواعد النشاط مقابل الإتقان، سير العمل الهندسي المدعوم بالذكاء الاصطناعي، وحدود النطاق الأساسية."
toc_max_heading_level: 3
---

import {
  ENGINEERING_PRINCIPLE,
  getCapabilityLabel,
  getCompetencyTierLabel,
  getEngineeringDepthScale,
  getFoundationalGapsMatrix,
  getGoverningStandard,
  getOutOfScopeForFoundation,
  getPrerequisiteSequenceRules,
  getRoadmap2027GapMatrix,
} from '@site/src/data/sreDevData';
import {DependencySequenceDiagram} from '@site/src/components/SreDev/Diagrams';

> **القاعدة الحاكمة:** {getGoverningStandard('ar')}

## 1. المبدأ الهندسي الأساسي {#1-core-engineering-principle}

<strong dir="ltr"><code>{ENGINEERING_PRINCIPLE}</code></strong>

1. **اجعله يعمل (Make it work):** افهم المتطلبات والقيود ومعايير القبول؛ وابنِ برمجيات وسكربتات تعالج مسارات النجاح والفشل بنظافة.
2. **اجعله صحيحاً (Make it right):** راجع التصميم والصلاحيات ونظافة الأسرار ومعالجة الأخطاء وقابلية القراءة والاختبارات، وأزل التعقيد غير الضروري.
3. **اجعله سريعاً (Make it fast):** قِس الكمون والمعالج والذاكرة والتكلفة السحابية أولاً؛ وحسّن استناداً إلى قياسات حقيقية لا تخمين مبكر.

---

## 2. مستويات القدرة الخمسة مقابل نشاط التعلم {#2-five-capability-levels-vs-learning-activity}

مشاهدة فيديو أو طلب سكربت من الذكاء الاصطناعي **لا** يعني إتقاناً مكتملاً. تُقيَّم حالة التقدم والقدرة التقنية بشكل مستقل:

| مستوى القدرة | المعنى | الحد الأدنى المطلوب للإثبات |
| --- | --- | --- |
| **الفهم (Understand)** | شرح ما يفعله المكون وسبب وجوده | شرح موجز ووعي بحالات الفشل بأسلوبك الخاص |
| **التنفيذ (Implement)** | الكتابة أو التعديل أو التهيئة بنظافة | كود مختبر مستقل أو PR مراجع تستطيع شرحه سطراً بسطر |
| **التشغيل (Operate)** | التشغيل ومراقبة السجلات وفحص العمليات والحاويات | مخرجات أوامر موثقة، فحوصات صحة، ورموز خروج |
| **استكشاف الأعطال (Troubleshoot)** | عزل السبب الجذري من الأعراض والتحقق من الإصلاح | توثيق العرض ← السجل/الإشارة ← السبب الجذري RCA ← الحل الموثق |
| **التحسين (Optimize)** | تحسين التكلفة أو السرعة أو الموثوقية بأمان | قياس قبل/بعد + سجل ADR يوثق المقايضات |

### مقياس العمق الهندسي من ستة مستويات (`L1–L6`) مقابل مستويات القدرة الخمسة {#six-level-engineering-depth-scale-l1l6-vs-five-capability-levels}

استخدم مقياس العمق الهندسي السداسي (`L1–L6`) جنباً إلى جنب مع مستويات القدرة الخمسة للتمييز بين الألفة المفاهيمية والجاهزية الوظيفية ومعمارية الأنظمة (التفاصيل الكاملة في [خريطة المنصات وSRE](/sre-dev/platform-and-sre#top-tier-competencies)):

<div className="sre-table-wrap">
  <table className="sre-table">
    <thead>
      <tr>
        <th>مقياس العمق (<code>L1–L6</code>)</th>
        <th>مستوى القدرة المقابل</th>
        <th>التعريف التشغيلي ومعيار الإثبات</th>
      </tr>
    </thead>
    <tbody>
      {getEngineeringDepthScale('ar').map((row) => {
        const capabilityMap = {
          L1: 'فهم (Understand)',
          L2: 'فهم ← تنفيذ موجّه',
          L3: 'تنفيذ (Implement)',
          L4: 'تشغيل + استكشاف أعطال',
          L5: 'تحسين (Optimize)',
          L6: 'تحسين + معمارية الأنظمة',
        };
        return (
          <tr key={row.code}>
            <td><strong>{row.label}</strong></td>
            <td><code>{capabilityMap[row.code]}</code></td>
            <td>{row.definition} <em>الإثبات:</em> {row.proofBar}</td>
          </tr>
        );
      })}
    </tbody>
  </table>
</div>

### تعريفات حالات التقدم {#progress-status-definitions}
- **مكتمل (Completed):** استيفاء معايير القبول وإثبات القدرة المستقل والتحقق منه.
- **قيد التنفيذ (In Progress):** دراسة نشطة أو تطبيق عملي جارٍ.
- **يحتاج مراجعة (Needs Review):** عمل مرفوع/مصرّح به ينتظر التحقق أو حلاً رسمياً (مثل حوكمة `fork: false` في HiveBox المرحلة 1).
- **لم يبدأ / مخطط (Not Started / Planned):** مجدول لمرحلة لاحقة في الخارطة؛ لا يُخلط أبداً في نسب الإتمام الحالية.
- **متوقف (Blocked):** متوقف صراحةً بسبب متطلب مسبق مفقود أو عطل غير محلول.

### مقياس نشاط التعلم (لا يساوي الإتقان) {#learning-activity-scale-does-not-equal-mastery}
<span dir="ltr"><code>Watched</code> -&gt; <code>Read</code> -&gt; <code>Discussed</code> -&gt; <code>Practised with Guidance</code> -&gt; <code>Implemented Independently</code> -&gt; <code>Tested</code> -&gt; <code>Operated</code> -&gt; <code>Troubleshot</code> -&gt; <code>Demonstrated in a Project</code></span>.

---

## 3. سير العمل الهندسي المدعوم بالذكاء الاصطناعي (نموذج صانع القرار) {#3-ai-assisted-engineering-workflow-decision-maker-model}

يسرّع الذكاء الاصطناعي كتابة القوالب المتكررة، لكن المهندس يحتفظ بملكية 100% للمعمارية والصحة والأمن والتشغيل:

1. حاول تفكيك المشكلة ورسم المعمارية الأولية بنفسك أولاً.
2. اطلب تلميحات مفاهيمية أو خيارات تصميمية قبل طلب التنفيذ الكامل.
3. افهم المدخلات والأعلام والاعتماديات والآثار الجانبية قبل قبول المخرجات المولّدة.
4. استخدم الذكاء الاصطناعي بوعي لتسريع الهيكلية المتكررة بعد وضوح المتطلبات.
5. دقّق الفروقات (diffs) واختيارات الحزم وصلاحيات الملفات والأسرار المضمنة.
6. اختبر المدخلات السليمة والمفقودة والخاطئة والمهل الزمنية وحالات الفشل.
7. افحص السجلات الفعلية ورموز الخروج وسلوك التراجع (regression).
8. برّر القرارات المحورية باستخدام **سجلات القرارات المعمارية الخفيفة (ADRs)** بدءاً من الوحدة 3.
9. تقدّم بثبات عبر الأساسيات دون الوقوع في فخ المثالية المفرطة.

---

## 4. حدود خارج النطاق الصريحة للأساسيات (الوحدة 2) {#4-explicit-out-of-scope-boundaries-for-core-foundation-module-2}

**لا** تعامل أياً مما يلي كعائق أو متطلب مسبق لإغلاق الوحدة 2 أو التقديم لوظائف DevOps المبتدئة:

<ul>
  {getOutOfScopeForFoundation('ar').map((item) => (
    <li key={item}>{item}</li>
  ))}
</ul>

---

## 5. التسلسل المعتمد على المتطلبات لعام 2027 وقواعد التحجيم {#dependency-sequence}

يُصنَّف كل موضوع جديد بدقة عبر **`عملي أساسي (Essential Practical)`** أو **`مفاهيمي (Conceptual)`** أو **`إلمام متقدم (Advanced Awareness)`** أو **`ما بعد الخارطة (Post-Roadmap)`** لتبقى الوحدة 2 رشيقة وتُنجز الوحدات `1–7` خلال **5–8 أشهر**:

<DependencySequenceDiagram />

<div className="sre-table-wrap">
  <table className="sre-table">
    <thead>
      <tr>
        <th>قاعدة التبعية</th>
        <th>فئة الحجم</th>
        <th>تعلّم أولاً (المتطلب المسبق)</th>
        <th>ثم افتح</th>
        <th>لماذا يهم الترتيب</th>
        <th>الموضع</th>
      </tr>
    </thead>
    <tbody>
      {getPrerequisiteSequenceRules('ar').map((row) => (
        <tr key={row.rule}>
          <td><strong>{row.rule}</strong></td>
          <td><code>{getCompetencyTierLabel(row.tier, 'ar')}</code></td>
          <td>{row.learnFirst}</td>
          <td>{row.thenUnlock}</td>
          <td>{row.whyOrderMatters}</td>
          <td><code>{row.mappedStages}</code></td>
        </tr>
      ))}
    </tbody>
  </table>
</div>

### مصفوفة التحقق من الكفاءات التسع (`الأهداف ← التقييم`) {#9-domain-competency-verification-matrix-objectives---assessment}

<div className="sre-table-wrap">
  <table className="sre-table">
    <thead>
      <tr>
        <th>المجال</th>
        <th>المستوى</th>
        <th>الموضع والمتطلبات المسبقة</th>
        <th>هدف التعلم</th>
        <th>العمل العملي / المخرج</th>
        <th>معيار التقييم</th>
      </tr>
    </thead>
    <tbody>
      {getRoadmap2027GapMatrix('ar').map((row) => (
        <tr key={row.domain}>
          <td><strong>{row.domain}</strong></td>
          <td><code>{getCompetencyTierLabel(row.tier, 'ar')}</code></td>
          <td><code>{row.placement}</code><br /><small>المتطلب المسبق: {row.prerequisites}</small></td>
          <td>{row.learningObjective}</td>
          <td>{row.practicalOrArtifact}</td>
          <td>{row.assessmentCriterion}</td>
        </tr>
      ))}
    </tbody>
  </table>
</div>

### ملخص الجسور التأسيسية المرحلية {#staged-foundational-bridges-summary}

<div className="sre-table-wrap">
  <table className="sre-table">
    <thead>
      <tr>
        <th>الجسر التأسيسي</th>
        <th>موضع الخارطة</th>
        <th>العمق المستهدف والتحقق</th>
      </tr>
    </thead>
    <tbody>
      {getFoundationalGapsMatrix('ar').map((gap) => (
        <tr key={gap.foundation}>
          <td><strong>{gap.foundation}</strong></td>
          <td><code>{gap.placement}</code></td>
          <td>{gap.depth}</td>
        </tr>
      ))}
    </tbody>
  </table>
</div>
