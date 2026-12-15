---
title: "تخصص البنية التحتية للذكاء الاصطناعي (ما بعد M7)"
sidebar_label: "بنية AI (بعد M7)"
sidebar_position: 7
description: "مراحل ما بعد الوحدة 7 (A–D) للتخصص في أنظمة GPU وتقديم نماذج vLLM/Triton ومراقبة DCGM/MIG وشبكات RDMA وFinOps التوكنات عبر LiteLLM."
toc_max_heading_level: 3
---

import {SourceBadge, StatusBadge} from '@site/src/components/SreDev/Badges';
import {SkillDistributionMatrix} from '@site/src/components/SreDev/SkillDistributionMatrix';
import {getAiInfraSpecializationStages} from '@site/src/data/sreDevData';

> **بوابة المتطلب الصارم (`Gate R5` مطلوبة):** كل ما في هذه الصفحة ينتمي حصراً إلى **تخصص ما بعد الأساسيات (`Future Specialization`)**. **لا** تدرس CUDA أو vLLM أو MIG أو شبكات عناقيد GPU قبل إغلاق الوحدات الأساسية `1–7` (مراحل `HiveBox` `1–6` + **مشروع التخرج المستقل للوحدة 7**).

<p><SourceBadge type="future" /> <StatusBadge status="Not Started" /></p>

---

## 1. لماذا تأتي بنية الذكاء الاصطناعي بعد هندسة المنصات الأساسية {#1-why-ai-infrastructure-sits-after-core-platform-engineering}

في مسح النخبة بالسوق B بتاريخ `2026-12-12` (**`AI Infra n = 16`**)، كانت أعلى التوقعات: **المعمارية والمقايضات (`62.5%`)**، **Python (`56.2%`)**، **Kubernetes (`50.0%`)**، **استدلال AI/GPU (`37.5%`)**، **Go/Rust/C++ (`31.2%`)**، **أمن سلسلة التوريد (`31.2%`)**، **FinOps (`25.0%`)**، **نواة Linux والأداء (`25.0%`)**، و**الشبكات العميقة (`18.8%`)**. دون انضباط Linux وKubernetes والشبكات وFinOps أولاً، فإن عناقيد GPU تضاعف بطء الشبكات والهدر المالي الباهظ فقط.

---

## 2. التدرج ذو المراحل الأربع بعد M7 (`المراحل A–D`) {#2-four-stage-post-m7-progression-stages-ad}

<div className="sre-gates-grid">
  {getAiInfraSpecializationStages('ar').map((st) => (
    <div key={st.stage} className="sre-card sre-gate-card">
      <div className="sre-list-head">
        <strong>{st.stage}: {st.title}</strong>
        <span className="sre-badge sre-badge--future">بعد Gate R5</span>
      </div>
      <ul className="sre-compact-list" style={{ marginTop: '0.5rem', gap: '0.4rem' }}>
        <li><strong>المتطلبات المسبقة:</strong> {st.prerequisites}</li>
        <li><strong>الحزمة التقنية الأساسية:</strong> <code>{st.coreTechnologies.join(' · ')}</code></li>
        <li><strong>التركيز الهندسي:</strong> {st.engineeringFocus}</li>
        <li><strong>المخرج القابل للقياس:</strong> {st.measurableArtifact}</li>
      </ul>
    </div>
  ))}
</div>

---

## 3. معيار القياس الإنتاجي (نهاية تخصص ما بعد M7) {#3-production-benchmark-rubric-ending-post-m7-specialization}

لإثبات جاهزية **مهندس منصات AI / معماري البنية التحتية للذكاء الاصطناعي (`L5–L6`)**، قدّم اختبار قياس واحداً قابلاً لإعادة الإنتاج يثبت:
1. **اتفاقية خدمة الاستدلال (SLA):** تقديم نموذج مفتوح الأوزان على Kubernetes عبر `vLLM` (مع عزل `MIG` أو تجمع عقد مخصص)، مع قياس `TTFT` و`TPOT` و`tokens/sec` وسلوك رفض الطابور تحت الحمل.
2. **مراقبة GPU:** ربط `NVIDIA DCGM Exporter` بلوحات Prometheus وGrafana لتتبع إشغال GPU SM وضغط ذاكرة VRAM/KV-cache وحدود الطاقة/الحرارة وأخطاء ECC.
3. **التوجيه الذكي للنماذج (`LiteLLM / AI Gateway`):** توجيه حسب التكلفة والكمون وحساسية البيانات بين الاستضافة المحلية والواجهات الخارجية مع قواطع الدائرة وميزانيات التوكنات لكل مستأجر (**`FinOps التكلفة لكل 1M توكن`**).
4. **مراجعة التهديد والتكلفة:** نموذج تهديد يغطي أوزان النماذج وسلسلة التوريد وعزل الأوامر/الأدوات، مع سجلات ADR لاقتصاديات الوحدة.

---

## 4. كتالوج مهارات البنية التحتية للذكاء الاصطناعي المصفّى {#4-filtered-ai-infrastructure-skill-catalog}

<SkillDistributionMatrix defaultDomain="AI Infra" />
