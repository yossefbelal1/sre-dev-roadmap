---
title: "النشر وأتمتة التقدم"
sidebar_label: "النشر والأتمتة"
sidebar_position: 9
description: "إعدادات استضافة GitHub Pages، مخطط progress.json المنقّح، سير عمل CI/CD بأقل صلاحية، وحواجز الخصوصية."
toc_max_heading_level: 3
---

# النشر على GitHub Pages ونظام التقدم المؤتمت {#github-pages-deployment--automated-progress-system}

توثق هذه الصفحة **معمارية الاستضافة على GitHub Pages** و**خط أنابيب تتبع التقدم المؤتمت** المبنيين فوق خط الأساس `P0–P2`.

> **بوابة صدق النشر:** تم التحقق من ملفات سير العمل وإعدادات المسار الفرعي محلياً؛ ويصبح الرابط العام `https://yossefbelal1.github.io/sre-dev-roadmap/` حياً فقط بعد الدفع إلى GitHub ورصد نجاح تشغيل `.github/workflows/deploy.yml`.

---

## 1. إعدادات المسار الفرعي والحفاظ على الأصل {#1-subpath-configuration--upstream-preservation}

- **إعدادات Docusaurus (`docusaurus.config.ts`):**
  - `url`: `https://yossefbelal1.github.io`
  - `baseUrl`: `/sre-dev-roadmap/`
  - `organizationName`: `yossefbelal1`
  - `projectName`: `sre-dev-roadmap`
  - `trailingSlash`: `true` (يحافظ على الروابط النسبية الأصلية مثل `../../projects/hivebox` دون اقتطاع `/sre-dev-roadmap/`)
- **معالجة الأصول والمسارات الآمنة للمسار الفرعي:**
  - يضيف `src/theme/MDXComponents.tsx` تلقائياً `baseUrl` لروابط `/img/` و`/research/` دون تعديل ملفات Markdown الأصلية.
  - يطابق `src/theme/DocItem/Content/index.tsx` مسار `/projects/hivebox` مع أو بدون `/sre-dev-roadmap/` وبأي لغة (`EN` / `AR`).
  - تبقى نسبة المؤلف الأصلي وإشعار رخصة `CC BY-SA 4.0` لمستودع [DevOpsHiveHQ/dynamic-devops-roadmap](https://github.com/DevOpsHiveHQ/dynamic-devops-roadmap) محفوظة حرفياً.

---

## 2. مخطط التقدم المنقّح (`progress.json`) {#2-sanitized-progress-schema-progressjson}

يعيش التقدم العام في [`static/data/progress.json`](pathname:///sre-dev-roadmap/data/progress.json) كمصدر وحيد للحقيقة لكلا الإصدارين العربي والإنجليزي، ويتطابق مع `schemas/progress.schema.json`:

| القدرة | الضمان التصميمي |
| --- | --- |
| **ثماني حالات للتعلم** | `Not Started`, `In Progress`, `Studied`, `Quiz Completed`, `Reviewed`, `Completed`, `Needs Review`, `Blocked` |
| **فصل النطاق** | حقل `experience_scope` صريح (`learning`, `practical_implementation`, `operational_experience`) مع تصنيف المسار أ/ب |
| **فصل بوابات المسار أ / المسار ب** | تتحكم `official_sections` و`official_practical_labs` والاختبار والمقابلة ومرحلة HiveBox في إغلاق الخارطة الأصلية؛ وتُتبع `extension_sections` و`extension_labs` بشكل مستقل دون حجب المسار أ. |
| **المعالم المتتبعة** | الوحدات `1–7`، مواضيع ومختبرات الوحدة 2 التفصيلية، `HiveBox Phases 1–7`، مشروع التخرج `Module 7 Capstone`، وبوابات الجاهزية `R0–R5` |
| **سجل تدقيق للإلحاق فقط** | يسجل `history[]` حقول `entry_id` و`timestamp` بـ UTC والانتقال و`evidence_url` و`source` و`actor` و`workflow_run_id` |
| **صفر إتمامات سابقة لأوانها** | نشر الموقع أو البنية (`P0–P2` + ثنائية اللغة) لا يضيف أي إغلاق غير مستحق لأي وحدة |

---

## 3. مسارات GitHub Actions (أقل صلاحية عبر `GITHUB_TOKEN`) {#3-github-actions-workflows-github_token-least-privilege}

### أ. نشر الموقع الثابت (`.github/workflows/deploy.yml`) {#a-static-site-deployment-githubworkflowsdeployyml}
- **المشغلات:** `push` على `main` و`workflow_dispatch`.
- **الصلاحيات:** `contents: read`، `pages: write`، `id-token: write`.
- **خطوات التنفيذ:**
  1. `python scripts/privacy_guard.py` (يحظر ملفات الملف الشخصي الخاصة والتوكنات والأسرار ومسارات المستخدم المحلية).
  2. `python scripts/update_progress.py --validate-only` (يتحقق من JSON schema وصيغ الروابط وقواعد الإتمام وسجل التاريخ).
  3. `npm ci && npm run build` (يبني نسختي الإنجليزية والعربية مع فحص `onBrokenLinks: 'throw'`).
  4. `actions/configure-pages@v5` -> `actions/upload-pages-artifact@v3` -> `actions/deploy-pages@v4`.

### ب. تحديث التقدم المؤتمت (`.github/workflows/update-progress.yml`) {#b-automated-progress-update-githubworkflowsupdate-progressyml}
- **المشغل:** `workflow_dispatch` يدوي أو عبر API يقبل `item_id` و`status` و`evidence_url` و`notes` و`confirm_completed` و`dry_run`.
- **تكامل ChatGPT Remote MCP (`integrations/mcp/`):** بوابة MCP عبر OAuth 2.1 + PKCE وStreamable HTTP (`integrations/mcp/server.py`) تتيح `get_current_progress` و`update_progress` و`get_workflow_status` (التفاصيل في [`docs/remote-mcp-deployment.md`](https://github.com/yossefbelal1/sre-dev-roadmap/blob/main/docs/remote-mcp-deployment.md)).
- **بوابات التحقق قبل الحفظ:** رفض المعرفات المجهولة، رفض القفز المباشر من `Not Started` أو `Blocked` إلى `Completed`، اشتراط `confirm_completed=true` ورابط `https://` عند `Completed`، رفض التكرار والبيانات الخاصة، وتشغيل `npm run build` قبل الرفع.

---

## 4. ضوابط الخصوصية الحرجة {#4-critical-privacy-controls}

- **سجل Dropbox الخاص يبقى خاصاً:** الملف `Youssef-Kamel-DevOps-Master-Profile.md` مستبعد في `.gitignore`، ويُفحص عبر `scripts/privacy_guard.py`، ولا يُرفع أبداً لأي فرع عام.
- **صفر أسرار في الكود أو السجلات:** لا تُخزن أي توكنات أو مسارات جهاز محلية أو تفاصيل شخصية/مالية/صحية/عائلية في `static/data/progress.json` أو سجلات GitHub Actions.
