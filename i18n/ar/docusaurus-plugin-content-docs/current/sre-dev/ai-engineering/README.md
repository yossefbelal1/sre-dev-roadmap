---
title: "هندسة عصر الذكاء الاصطناعي وبوابات CI"
sidebar_label: "هندسة عصر الذكاء الاصطناعي"
sidebar_position: 6
description: "كيف تتكامل البرمجة المدعومة بالذكاء الاصطناعي وبوابات أمن CI (gitleaks مقابل Trivy) وتشخيصات MCP وبنية AI بعد M7 دون ضجيج أو تبنٍّ أعمى للأدوات."
toc_max_heading_level: 3
---

import {SkillDistributionMatrix} from '@site/src/components/SreDev/SkillDistributionMatrix';

> **القاعدة:** لا تجعل أدوات الذكاء الاصطناعي بديلاً عن الفهم التأسيسي، و**لا** تدرس تفاصيل عناقيد GPU (`vLLM`, `CUDA`, `DCGM`, `RDMA`) قبل إغلاق الهندسة الأساسية عند **الوحدة 7 (`Gate R5`)**.

---

## 1. التوزيع التدرّجي لمهارات عصر الذكاء الاصطناعي {#1-progressive-placement-of-ai-era-engineering-skills}

| المرحلة | فئة مهارة الذكاء الاصطناعي | عمق التعلم | الضابط الهندسي الصارم |
| --- | --- | --- | --- |
| **M1-M2 (`P0`)** | أساسيات LLM (`التوكنات/السياق/عدم اليقين`)، صفر أسرار في الأوامر، التدقيق سطراً بسطر لأوامر Bash/Linux | `Understand` | مراجعة كل أمر مولّد بالذكاء الاصطناعي (`rm`, `chmod`, `sudo`, جدار الحماية) سطراً بسطر؛ مع إبقاء M2 مركزة على Linux وPython. |
| **M3 (`المسار ب`)** | **وكلاء كتابة الكود والاختبارات بالذكاء الاصطناعي** (`Copilot` / `Claude Code`) في FastAPI و`pytest` | `Awareness -> استخدام حذر` | مسموح به **حصراً فوق بوابات CI الحتمية** (`Ruff + pytest + gitleaks + Trivy`). ويحتفظ المهندس بملكية 100% للـ diff والأمان. |
| **M4-M5 (`المسار ب`)** | فرز أحداث K8s وفحص مخاطر `terraform plan` بمساعدة AI *(بعد السحابة اليدوية وتصميم الأنظمة)* | `Awareness` | جمع أدلة `kubectl describe/logs` أو `terraform plan` + `Trivy config` أولاً؛ وتحقق بشري من KMS وIAM وقائمة التكلفة قبل `apply`. |
| **M6 (`المسار ب`)** | **مراقبة أولاً `AIOps` + `MCP` للقراءة فقط** ومفاهيم **`CI->MLOps` / `LLM->RAG`** | `Understand` | يفرض **المراقبة ← AIOps**، و**CI/CD ← MLOps**، و**LLM ← RAG** (`مفاهيمي` فقط — والبناء الكامل بعد M7). |
| **ما بعد M7 (`مسار مستقبلي`)** | **البنية التحتية للذكاء الاصطناعي وMLOps الإنتاجي (`المراحل A–D`)**: `vLLM`, `GPU Operator`, `DCGM`, `RDMA`, `LiteLLM`, `Token FinOps` | `Deferred` | يُفتح رسمياً فقط بعد اجتياز **مشروع تخرج الوحدة 7 (`Gate R5`)**. |

---

## 2. بوابات أمن CI المنفصلة (`gitleaks` مقابل `Trivy`) {#2-separated-ci-security-gates-gitleaks-vs-trivy}

يسرّع الذكاء الاصطناعي وتيرة طلبات الدمج PRs — ما يرفع خطر تسريب الاعتماديات أو حزم مصابة أو ملفات Kubernetes متساهلة. بدءاً من **الوحدات 3–4 (`المسار ب`)**، يُفصل الفحص الأمني إلى بوابات نجاح/فشل مستقلة:

| البوابة | الأداة | هدف الفحص الدقيق | معيار النجاح / الفشل في CI |
| --- | --- | --- | --- |
| **1. التدقيق ونظافة الطبقات** | `Ruff` + `Hadolint` | كود Python (`app/`, `tests/`) وأفضل ممارسات `Dockerfile` (`non-root`, الكاش، تثبيت الطبقات) | رمز خروج `0` مطلوب قبل البناء (`Pylint` اختياري للتوافق الأصلي) |
| **2. كشف الأسرار** | **`gitleaks`** | **سجل التعديلات Git commit history**، فروقات PRs، والملفات المتتبعة بحثاً عن مفاتيح API وتوكنات ومفاتيح خاصة | **نجاح صارم = `0` أسرار غير معتمدة**؛ أي تسريب يوقف الدمج ويوجب تدوير المفتاح |
| **3. ثغرات الاعتماديات ونظام الملفات** | **`Trivy` (`trivy fs`)** | `requirements.txt` / `pyproject.toml` وحزم نظام الملفات | رمز خروج `1` عند وجود ثغرات **`CRITICAL` قابلة للإصلاح** (حفظ `JSON/SARIF`) |
| **4. ثغرات صورة الحاوية** | **`Trivy` (`trivy image`)** | صورة Docker المبنية كاملة (حزم نظام الأساس + Python) قبل الدفع إلى `GHCR` | رمز خروج `1` على ثغرات `CRITICAL` القابلة للإصلاح + التحقق من التشغيل بـ `non-root` |
| **5. أخطاء تهيئة IaC وManifests** | **`Trivy` (`trivy config`)** | `Dockerfile`، ملفات K8s، قوالب Helm، وملفات Terraform HCL (`M4-M6`) | إفشال PR عند أي خطأ تهيئة `CRITICAL` أو `HIGH` (`privileged`, حدود مفقودة، `0.0.0.0/0`) |

---

## 3. كتالوج مهارات عصر الذكاء الاصطناعي والبنية المؤجلة {#3-ai-era--deferred-ai-infrastructure-catalog}

<SkillDistributionMatrix defaultDomain="AI-Era" />

> **حدود المسار التالي (`P2` متاح — تطبق بوابة ما بعد M7):** تتوفر صفحات التعمق الآن في [تخصص البنية التحتية للذكاء الاصطناعي (`/sre-dev/ai-infrastructure`)](/sre-dev/ai-infrastructure) (`المراحل A–D`: `vLLM / Triton`, `NVIDIA GPU Operator / MIG / DCGM`, `RDMA / RoCEv2 / InfiniBand`, `بوابات AI وFinOps التوكنات`) وفي [أمن السحابة وهندسة FinOps (`/sre-dev/cloud-security-finops`)](/sre-dev/cloud-security-finops). تظل مسارات GPU والاستدلال مقفلة بصرامة خلف **الوحدة 7 (`Gate R5`)** للحفاظ على زخم الأساسيات `M1–M7`.
