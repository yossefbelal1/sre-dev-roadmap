---
title: "لوحة متابعة SRE Dev"
sidebar_label: "لوحة متابعة SRE Dev"
sidebar_position: 1
description: "متتبع تشغيلي مركزي يفصل حالة محتوى الموقع عن إتقان المتعلم الموثق، والمسار أ الأصلي عن امتدادات المسار ب، وبوابات الأدلة."
slug: /sre-dev
toc_max_heading_level: 2
---

import {SreDevDashboard} from '@site/src/components/SreDev/SreDevDashboard';

يمدّ هذا المركز **خارطة DevOps الديناميكية** الأصلية ليصبح المرجع التشغيلي العملي لرحلة الهندسة **القائمة على المنصات أولاً (Platform-first)، والمدعومة بمبادئ SRE، والموجهة نحو عصر الذكاء الاصطناعي** دون تغيير تسلسل الوحدات السبع الرسمي.

<SreDevDashboard />

## حواجز الفصل بين المسارين {#track-separation-guardrails}

- **المسار أ — متطلبات الخارطة الأصلية:** محفوظة حرفياً عبر [الأساسيات](/foundations) و[المشاريع](/projects) و[المقابلات](/interview). ويقيس إتمام الوحدات الرسمي المتطلبات الأصلية بدقة.
- **المسار ب — الامتدادات الهندسية لـ SRE Dev:** الأسس التشغيلية العملية (`HTTP/REST`، استذكار مكتبات Python الست، `8 سيناريوهات RCA`، بوابات `gitleaks + Trivy` في CI، جسر شبكات السحابة، سجلات `ADRs`، مختبرات التكلفة الواعية، و`SLOs`/تقارير ما بعد الحادث) موثقة بجانب كل وحدة دون نسبتها إلى المؤلف الأصلي.
- **استقلالية الأبعاد الخمسة:** تحديث الصفحات عبر **`P0`–`P2`** يغيّر **حالة محتوى الخارطة** فقط (`P0 Done · P1-A Done · P1-B Done · P2 Done`). بينما يبقى تقدم المتعلم مقيداً بدليل التنفيذ والشرح واستكشاف الأعطال (`M1: مكتمل / امتداد يحتاج مراجعة · M2: قيد التنفيذ · M3–M7: لم يبدأ`).

## مراجع SRE Dev المتاحة (`P0–P2`) {#available-sre-dev-references-p0p2}

- [لوحة النظرة العامة](/sre-dev) · [تقدم التعلم](/sre-dev/learning-progress) · [متتبع HiveBox](/sre-dev/hivebox) · [الجاهزية الوظيفية (R0–R5)](/sre-dev/career-readiness) · [الخطوات التالية](/sre-dev/next-actions) — لوحة تشغيلية من خمس صفحات تُغذّى مباشرة من `static/data/progress.json`.
- [دفتر التقدم والأدلة](/sre-dev/progress-evidence) — خط الأساس المؤرخ `2026-12-14` عبر المسارين أ وب والتحقق من طلبات دمج HiveBox.
- [المعايير الهندسية ومستويات الكفاءة](/sre-dev/engineering-standards) — `الفهم ← التنفيذ ← التشغيل ← استكشاف الأعطال ← التحسين`، ومقياس العمق `L1–L6`، وانضباط المراجعة مع الذكاء الاصطناعي.
- [الجاهزية الوظيفية وبوابات الأدلة](/sre-dev/career-readiness) — بوابات الأدلة `R0–R5` (`Execute + Explain + Troubleshoot`)، لقطة سوق العمل القصدية `2026-12-12`، وحركية الأسواق الثلاثة.
- [خريطة هندسة المنصات وSRE](/sre-dev/platform-and-sre) — منع تضخم الأدوات (`Hands-on / Understand / Awareness / Deferred`)، وخريطة الكفاءات التسع (`L1–L6`).
- [هندسة عصر الذكاء الاصطناعي وبوابات CI](/sre-dev/ai-engineering) — بوابات CI الحتمية (`gitleaks` مقابل `Trivy`)، وسير عمل وكلاء الذكاء الاصطناعي الآمن.
- [تخصص البنية التحتية للذكاء الاصطناعي (ما بعد M7)](/sre-dev/ai-infrastructure) — مراحل ما بعد التخرج `Stages A–D` (`vLLM/Triton`, `GPU Operator/MIG/DCGM`, `RDMA/RoCEv2`, `LiteLLM/Token FinOps`) المقفلة خلف `Gate R5`.
- [أمن السحابة وهندسة FinOps](/sre-dev/cloud-security-finops) — هوية Zero-Trust IAM، دفاع سلسلة التوريد (`gitleaks`, `Trivy`, `SBOM`, `Cosign`, `Kyverno`)، وحوكمة التكلفة السحابية.
- [النشر وأتمتة التقدم](/sre-dev/deployment-automation) — إعداد النشر الفرعي على GitHub Pages، مخطط `progress.json`، وسير عمل CI/CD وحواجز الخصوصية.
- [تدقيق مواءمة الخارطة](/sre-dev/roadmap-alignment-audit) — تدقيق معمارية الخارطة الحالية، وفصل بوابات المسار أ والمسار ب، ومزامنة التقدم.
- صفحات الوحدات الأساسية والمشروع المحدثة عبر `P0–P1-B` (محتوى الموقع مكتمل؛ وتقدم المتعلم يبقى محفوظاً دون تضخيم): [الوحدة 1](/foundations/module-01) · [الوحدة 2](/foundations/module-02) · [الوحدة 3](/foundations/module-03) · [الوحدة 4](/foundations/module-04) · [الوحدة 5](/foundations/module-05) · [الوحدة 6](/foundations/module-06) · [الوحدة 7](/foundations/module-07) · [مشروع HiveBox](/projects/hivebox)
