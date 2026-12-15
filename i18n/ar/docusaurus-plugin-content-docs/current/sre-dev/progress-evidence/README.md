---
title: "دفتر التقدم والأدلة"
sidebar_label: "التقدم والأدلة"
sidebar_position: 2
description: "دفتر أدلة بخمسة أبعاد يفصل تحديثات محتوى الموقع عن تقدم التعلم في المسار أ والإثبات العملي في المسار ب والخبرة الإنتاجية."
toc_max_heading_level: 3
---

import {SourceBadge, StatusBadge} from '@site/src/components/SreDev/Badges';

> **تاريخ خط الأساس التعليمي الموثق:** `2026-12-14` (مشتق من `Youssef-Kamel-DevOps-Master-Profile.md`، ومجلد `Progress Updates/` على Dropbox، والفحص الحي لمستودع GitHub [`yossefbelal1/Hivebox`](https://github.com/yossefbelal1/Hivebox)).
> **تصحيح حرج:** تسليم تحديثات التوثيق `P0`–`P2` يُكمل **حالة محتوى الخارطة** على هذا الموقع فقط — ولا يضع علامة «تم التعلم» أو «مكتمل» على `الوحدة 1` أو `الوحدة 2` أو أي من الوحدات `M3–M7`.

---

## 1. نموذج الفصل ذو الأبعاد الخمسة {#1-five-dimension-separation-model}

| البُعد | ما يقيسه | حالة خط الأساس (`2026-12-14`) | القاعدة الصارمة |
| --- | --- | --- | --- |
| **1. حالة محتوى الخارطة** | تحديثات التوثيق المنشورة في الموقع | `P0 Done` · `P1-A Done` · `P1-B Done` · `P2 Done` | تحديثات الموقع لا تتحول أبداً إلى تقدم دراسي. |
| **2. تقدم التعلم (المسار أ)** | مخرجات `devopsroadmap.io` الرسمية | M1 `مكتمل` · M2 `قيد التنفيذ` · M3-M7 `لم يبدأ` | يُقاس فقط مقابل الوحدات والاختبارات وHiveBox الرسمية. |
| **3. الجاهزية الهندسية (المسار ب)** | امتدادات SRE Dev التشغيلية | امتداد M1 `يحتاج مراجعة` · إثبات M2 العملي `قيد التنفيذ` (مختبر مكتبات Python مكتمل؛ باقي التدريبات مفتوحة) · M3-M7 `لم يبدأ` | لا يُنسب إلى الخارطة الأصلية، ولا يُخفَّض عن معيارنا الشخصي. |
| **4. إتقان المهارات والأدلة** | أوامر قابلة للتشغيل، PRs، سجلات فشل+نجاح، ملاحظات RCA، وسجلات ADR | موثق فقط حيث ثبت (`المشاهدة != الإتمام`) | المشاهدة غير الموثقة أو الملاحظات تظل نشاطاً لا إتقاناً. |
| **5. الخبرة الإنتاجية** | تشغيل فعلي لأنظمة إنتاجية بمستخدمين حقيقيين ومناوبات | `0 سنوات` (خط أساس مختبرات ومحفظة مشاريع) | يُصرّح به بصدق في السير الذاتية والمقابلات دون تضخيم. |

---

## 2. الوحدة 1 مقابل HiveBox المرحلة 1 (فصل صريح) {#2-module-1-vs-hivebox-phase-1-separated-explicitly}

| العنصر | حالة المتعلم | المسار والأصل | الدليل والتوضيح |
| --- | --- | --- | --- |
| **دراسة الوحدة 1 (1.1–1.7، الاختبار، المقابلة والمختبر)** | <StatusBadge status="Completed" /> | <SourceBadge type="original" /> | تأكد إغلاق الوحدة 1 الأصلية في السجل الخاص: الأقسام 1.1–1.7 والاختبار وأسئلة المقابلة والمختبر العملي والعمل الوظيفي لـ HiveBox المرحلة 1 مكتملة. ويبقى امتداد المسار ب 1.1 وملاحظة حوكمة `fork: false` بحالة `يحتاج مراجعة` بشكل مستقل دون خفض حالة الوحدة 1. |
| **HiveBox المرحلة 1 (إعداد المستودع وKanban)** | <StatusBadge status="Completed" /> | <SourceBadge type="original" /> | العمل الوظيفي للمرحلة 1 مكتمل. وتبقى ملاحظة تباين حوكمة `fork: false` منفصلة بحالة `يحتاج مراجعة` دون حجب المرحلة أو الوحدة 1. |

---

## 3. خط أساس الوحدات الأساسية 1–7 {#3-core-modules-17-learner-baseline}

| الوحدة | المسار أ (الأصلية) | المسار ب (SRE Dev) | المستوى المستهدف | الأدلة المسجلة / البوابة الفورية |
| --- | --- | --- | --- | --- |
| [الوحدة 1: مرحباً بك في عالم DevOps](/foundations/module-01) | <StatusBadge status="Completed" /> | <StatusBadge status="Needs Review" /> | `Understand` | أُغلق المسار أ بالكامل. يبقى امتداد المسار ب 1.1 بحالة «يحتاج مراجعة» مستقلاً؛ وملاحظة حوكمة `fork: false` منفصلة كذلك. |
| [الوحدة 2: الأساسيات — جوهر DevOps](/foundations/module-02) | <StatusBadge status="In Progress" /> | <StatusBadge status="In Progress" /> | `Implement` | **الوحدة النشطة.** 111/111 موضوعاً فرعياً تمت دراستها؛ والقسمان 2.2 و2.3 مكتملان بينما تحتاج 2.1 و2.4–2.8 مراجعة. HiveBox المرحلة 2 CLI ومختبر مكتبات Python المتكامل مكتملان. تبقى باقي التدريبات التشغيلية والاختبار الرسمي وأسئلة المقابلة مفتوحة. |
| [الوحدة 3: البداية — وضع الأساس](/foundations/module-03) | <StatusBadge status="Not Started" /> | <StatusBadge status="Not Started" /> | `Implement` | مقيدة بإغلاق الوحدة 2 + بوابة Gate R0 (حدّث P1-A بوابات أمن CI ومواصفات HiveBox المرحلة 3). |
| [الوحدة 4: التوسع — بناء الهيكل](/foundations/module-04) | <StatusBadge status="Not Started" /> | <StatusBadge status="Not Started" /> | `Operate` | مجدولة بعد Gate R1 (أضاف P1-A جسر الشبكات وتصحيح K8s والقياس وقواعد التكلفة). |
| [الوحدة 5: التحول — إتمام البنية](/foundations/module-05) | <StatusBadge status="Not Started" /> | <StatusBadge status="Not Started" /> | `Operate` | مجدولة بعد Gate R2 / الوحدة 4 (أضاف P1-B حالة Terraform البعيدة، ميزانية AWS، `/readyz`، و`Loki + trace_id` وADRs #4–#5). |
| [الوحدة 6: التحسين — الاستمرار في التطوير](/foundations/module-06) | <StatusBadge status="Not Started" /> | <StatusBadge status="Not Started" /> | `Troubleshoot` | مجدولة بعد Gate R3 / الوحدة 5 (أضاف P1-B مؤشرات SLI/SLO، Blameless Postmortems، اختبار `k6`، Argo CD + Kyverno + Cosign، وتدريبات DR). |
| [الوحدة 7: مشروع التخرج](/foundations/module-07) | <StatusBadge status="Not Started" /> | <StatusBadge status="Not Started" /> | `Optimize` | إغلاق إلزامي مستقل للأساسيات (`Gate R5`) يفتح تخصص بنية الذكاء الاصطناعي. |

---

## 4. تدقيق مواضيع الوحدة 2 التفصيلي (`المسار أ` مقابل `المسار ب`) {#4-module-2-granular-topic-audit-track-a-vs-track-b}

- **المسار أ — متطلبات الوحدة 2 الرسمية:** أساسيات Python (`2.1`)، أدوات التطوير (`2.2`)، أساسيات Git (`2.3`)، أساسيات Linux (`2.4`)، الأدوات الشائعة (`2.5`)، برمجة Bash (`2.6`)، أساسيات Docker وCLI (`2.7–2.8`)، الاختبار الرسمي، HiveBox المرحلة 2 (`CLI v0.0.1`)، وأسئلة المقابلة الرسمية. *(Docker Compose مستبعد صراحةً من القسم الرسمي 2.8).*
- **المسار ب — امتدادات SRE Dev التشغيلية (غير رسمية):** أساسيات HTTP/DNS/REST/JSON؛ دراسة ومختبر مكتبات Python العملي المتكامل (`os, json, subprocess, requests`) — مكتمل 2026-12-13 باجتياز 10/10 اختبارات وحدة وتشغيل سليم دون ادعاء إتقان `venv`/`pip` منفصلاً؛ و8 سيناريوهات RCA لـ Linux/الشبكات، والنظافة الأمنية لليوم الأول، و**`سكربت فحص الصحة بـ Bash`** (`ممارسة SRE Dev مطلوبة`)، وأداة `Python System Inspector`. اجتياز **Gate R0** يتطلب إثباتات المسارين معاً دون نسب المسار ب للمنهج الرسمي.

---

## 5. لقطة HiveBox وبيئة المختبر الداعمة {#5-hivebox-supporting-environment-snapshot}

- **مستودع HiveBox ([`yossefbelal1/Hivebox`](https://github.com/yossefbelal1/Hivebox)):** المرحلة 1 `مكتملة` (العمل الوظيفي؛ وملاحظة `fork: false` تبقى `يحتاج مراجعة` بشكل مستقل)؛ المرحلة 2 `مكتملة` (طابعة CLI `v0.0.1` بـ Python 3.11-slim عبر `PR #6` على RHEL 9.8 — CLI فقط لا REST API بعد)؛ المراحل 3–7 `لم تبدأ`.
- **مختبر الجهاز الافتراضي المحلي (`2026-11-25`):** VirtualBox `yossef@RedHatLap` (RHEL 9.7/9.8)، لقطات LVM `vg01` / XFS / `/etc/fstab`، Docker `29.9.3`، Python `3.9.25`.
- **مشاريع داعمة سابقة:** `yossefbelal1/AutoTele` (Python/asyncio/Telethon/PostgreSQL/Docker) و`yossefbelal1/devops-command-center` (نموذج أولي لواجهة المتابعة) — تُعامل كخلفية داعمة تتطلب تدقيقاً مستقلاً قبل أي ادعاء إنتاجي.
