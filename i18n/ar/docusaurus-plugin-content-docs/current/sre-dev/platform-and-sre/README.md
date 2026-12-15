---
title: "خريطة هندسة المنصات وSRE"
sidebar_label: "خريطة المنصات وSRE"
sidebar_position: 5
description: "تدرج هندسة المنصات أولاً المدعومة بمبادئ SRE والمقفل خلف الوحدة 7 مع ضوابط صارمة من 4 مستويات لمنع تضخم الأدوات."
toc_max_heading_level: 3
---

import {SkillDistributionMatrix} from '@site/src/components/SreDev/SkillDistributionMatrix';
import {CompetencyAndDepthMap} from '@site/src/components/SreDev/CompetencyAndDepthMap';
import {ProgressSeparationDiagram} from '@site/src/components/SreDev/Diagrams';
import {getCareerSequenceDirective} from '@site/src/data/sreDevData';

> **توجيه المسار المهني:** `{getCareerSequenceDirective('ar')}`

---

## 1. التسلسل المقفل وقواعد منع التضخم {#1-strictly-locked-sequence--anti-bloat-rules}

<ProgressSeparationDiagram />

### حوكمة عمق الأدوات (منع تشعب الأدوات) {#tool-depth-governance-preventing-tool-sprawl}
لا نحول أبداً كل أداة تُذكر في إعلانات الوظائف إلى مختبر إلزامي. يُصنَّف كل موضوع منصة أو SRE أو ذكاء اصطناعي بدقة عبر أربعة مستويات عمق:
- **تطبيق عملي (`Hands-on` — إثبات مطلوب):** **أداة واحدة مختارة عالية الأثر لكل خانة معمارية** (`Terraform` للـ IaC، `Argo CD` لـ GitOps، `Helm + Kustomize` للحزم، `Kyverno` لسياسات K8s، `Prometheus + Grafana + Loki` للمراقبة، `gitleaks + Trivy` لبوابات CI).
- **فهم (`Understand`):** الآلية الأساسية، مسار الحزمة/الفشل، أو الحدود الأمنية.
- **إلمام فقط (`Awareness Only` — دون مختبر إلزامي):** معرفة سبب وجود تقنيات مثل **`Backstage / Port`** و**`Crossplane`** و**`Karpenter`** و**`OpenTofu`** و**`Pulumi`** و**`Floci`** ومقايضاتها — دون تعطيل التقدم الأساسي لإعداد خمس بوابات متداخلة.
- **مؤجل (`Deferred` — ما بعد M7 فقط):** مخصص لتخصص ما بعد التخرج (`vLLM`, `GPU Operator`, `DCGM`, `RDMA/InfiniBand`).

---

## 2. تدرج هندسة المنصات من ثلاث طبقات {#2-three-layer-platform-engineering-progression}

| بُعد المنصة | الطبقة 1: أساسيات التوظيف (`M3-M6`) | الطبقة 2: مهندس منصات (`M6-M7 وما بعد الأساسيات`) | الطبقة 3: مهندس منصات أول / التوسع |
| --- | --- | --- | --- |
| **IaC والحزم** | وحدات `Terraform` + الحالة البعيدة + `Plan-in-PR`، و`Helm` + `Kustomize` (`Hands-on`) | كتالوج وحدات داخلي قابل لإعادة الاستخدام وقوالب `Golden Path` لـ CI/CD (`Hands-on`) | حوكمة الانحراف متعددة البيئات، و`OpenTofu`/`Pulumi` (`Awareness -> حسب الدور`) |
| **GitOps والحواجز** | `Argo CD` Pull GitOps + `Trivy config` (`Hands-on`) | سياسات **`Kyverno`** ككود + العزل المرن (`Namespace/RBAC/Quota/NetworkPolicy`) (`Hands-on`) | التحقق بتوقيع `Cosign`، `Argo Rollouts` Canary، مشغلات مخصصة (`Awareness`) |
| **الأسرار والهوية** | صفر أسرار نصية في Git؛ نظافة أسرار K8s و`.env` (`Hands-on`) | هوية أحمال العمل ونمط `External Secrets Operator` (`Understand / M5-6`) | أسرار ديناميكية قصيرة العمر (`Vault` للمؤسسات) (`Deferred / حسب الدور`) |
| **تجربة المطور IDP والخدمة الذاتية** | فحوصات محلية وCI قابلة لإعادة الإنتاج (`Ruff`, `Kind`)، وREADMEs وADRs واضحة (`Hands-on`) | عقلية المنتج (`DORA` وقوالب GitOps ذاتية الخدمة) (`Understand -> M7`) | بوابة **`Backstage / Port`** وتراكيب **`Crossplane`** (`Awareness في الأساسيات ← عمق لاحقاً`) |
| **FinOps** | قائمة المختبر الواعي بالتكلفة (`تنبيهات AWS + الهدم الآمن`) (`Hands-on M4-5`) | ضبط أحجام `requests/limits` في K8s والوعي بتكلفة العنقود (`Hands-on M6`) | استرداد التكلفة عبر `OpenCost`/`Kubecost` وعقد Spot بـ `Karpenter` (`Awareness -> التوسع`) |

---

## 3. الدمج التدريجي لقدرات SRE (صفر حشو مبكر في M2) {#3-sre-capabilities-progressive-integration-zero-early-m2-stuffing}

| المرحلة | قدرات SRE المدمجة | لماذا وُضعت هنا |
| --- | --- | --- |
| **M2 (`المسار ب`)** | **8 تدريبات RCA لـ Linux/الشبكات**، المهل، رموز الخروج، إشارات السجلات | يبدأ استكشاف الأعطال التشغيلي بالمضيفين والمنافذ وDNS والسجلات قبل المصطلحات الموزعة. |
| **M3 (`المسار ب`)** | محاكاة أعطال المزودين (`5xx/timeout/stale`)، `Configurable Freshness`، وسجلا `ADR #1-2` | يجب إثبات موثوقية الكود قبل نشره على منسقات الحاويات. |
| **M4 (`المسار أ+ب`)** | **`Prometheus + Grafana`**، **الإشارات الذهبية (`Latency/Traffic/Errors/Saturation`)**، أول **`SLI`** عبر `/metrics`، فحوصات Kubernetes وإيقاف `SIGTERM` | يقدم القياس الحي في اللحظة نفسها التي تعمل فيها أول خدمة بالحاويات على K8s. |
| **M5 (`المسار أ+ب`)** | السجلات المركزية (`Grafana Alloy + Loki`)، **ربط `trace_id`**، فحص `/readyz` المعتمد على التبعيات (`Valkey + S3`)، واختبارات الفشل | تتطلب التبعيات الموزعة تتبع الأعطال عبر حدود الكاش والتخزين. |
| **M6 (`المسار ب`)** | **`SLIs / SLOs / ميزانيات الأخطاء`**، تنبيهات الاحتراق، **دورة الحوادث**، **تقارير Blameless Postmortems**، **خط أساس أداء `k6`**، و**تدريب الاستعادة DR (`RPO/RTO`)** | يسد غياب هندسة الموثوقية الكاملة داخل M6 دون تأخير الوحدات المبكرة. |
| **M7 (`Gate R5`)** | معيار الدفاع الكامل لـ SRE (`مواصفات SLO + 3 Runbooks + تدريب DR + Postmortem + ورقة التكلفة`) | المرساة العملية الرسمية التي تفتح تخصصات ما بعد M7. |

---

## 4. توزيع المهارات الهندسية القابل للتصفية (`كتالوج v3 الرئيسي`) {#4-filterable-engineering-skill-distribution-v3-master-catalog}

<SkillDistributionMatrix />

---

## 5. خريطة الكفاءات التسع، مقياس العمق السداسي (`L1–L6`) والتمايز المهني {#top-tier-competencies}

<CompetencyAndDepthMap />
