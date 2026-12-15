---
title: "الوحدة 2: الأساسيات — جوهر DevOps"
sidebar_label: "2. الأساسيات — جوهر DevOps"
description: "تعلّم أساسيات Python وأدوات التطوير الشائعة وGit، ثم اكتسب أساسيات Linux والأدوات وبرمجة Bash وأساسيات Docker — وأخيراً التطبيق العملي في مشروع HiveBox."
image: /img/devops-core-preview.png
toc_max_heading_level: 2
tags:
  - Bash
  - Code
  - Containers
  - Development
  - Docker
  - Git
  - Linux
  - Operating System
  - Python
keywords:
  - Bash
  - Code
  - Containers
  - Development
  - Docker
  - Git
  - Linux
  - Operating System
  - Python
---

import {TargetAudience} from '@site/src/components/Audience';
import ModuleHeader from '@site/src/components/ModuleHeader';
import Quiz from '@site/src/components/Quiz';
import QuizData from '@site/docs/foundations/module-02/module-02-quiz.json';
import {SourceBadge, StatusBadge} from '@site/src/components/SreDev/Badges';
import {HttpRequestFlowDiagram} from '@site/src/components/SreDev/Diagrams';
import {
  ModuleGateSection,
  ModuleOverviewPanel,
  SectionAccordion,
  SupportingActivitiesDrawer,
} from '@site/src/components/Roadmap/ModuleExperience';

<ModuleHeader />

<p align="center">
  <img class="module-overview-image" alt="نظرة عامة على الوحدة" border="0" width="90%"
    src={require('@site/docs/foundations/module-02/module-02-overview.png').default} />
</p>

## نظرة عامة على الوحدة {#module-overview}

<ModuleOverviewPanel
  moduleNum={2}
  focusAreasText="البرمجة (40%)، نظام التشغيل (40%)، الحاويات (20%)"
  objectives={["تعلّم أساسيات Python وأدوات التطوير الشائعة وأساسيات Git.", "اكتساب أساسيات Linux وأدوات سطر الأوامر الشائعة ومهارات برمجة Bash.", "تغطية أساسيات Docker والحاويات مع أداة CLI لمشروع HiveBox المرحلة 2."]}
/>

<SectionAccordion sectionId="sec-2-1" anchorId="21-code---python-fundamentals" title="2.1 البرمجة — أساسيات Python" defaultOpen={true}>

## 2.1 البرمجة — أساسيات Python {#21-code---python-fundamentals}

<img class="img-right" align="right" width="25%" src="/img/topics/code.png"></img>

### الجمهور {#21-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#21-what-you-need-to-know}

- كبداية، تحتاج إلى تعلم لغة برمجة حقيقية.
- تعد Python بداية ممتازة ومن أكثر لغات البرمجة انتشاراً اليوم.
- تعلّم الأساسيات مثل أنواع البيانات، تدفق التحكم، الحلقات، والدوال.
- الأهم ليس تعلم الصياغة فحسب، بل تبني عقلية المطور (أي لا تكتب كود Python بأسلوب سكربتات Bash!).
- سيتم تغطية المواضيع المتقدمة في الوحدات اللاحقة.

:::tip
إذا كنت قادماً من خلفية تطوير، يمكنك استخدام أي لغة تعرفها، مع بقاء Python أو Golang خيارين موصى بهما.
:::

### المصادر {#21-resources}

- [Learn Python - Codecademy](https://www.codecademy.com/learn/learn-python): مسار تفاعلي خطوة بخطوة لاكتساب أساسيات Python.
- [Python Track - Exercism](https://exercism.org/tracks/python): أكثر من 130 تمريناً عبر 16 مفهوماً في Python (أنهِ قسم `Learning Exercise` فقط).

</SectionAccordion>

<SectionAccordion sectionId="sec-2-2" anchorId="22-code---common-development-tools" title="2.2 البرمجة — أدوات التطوير الشائعة" defaultOpen={false}>

## 2.2 البرمجة — أدوات التطوير الشائعة {#22-code---common-development-tools}

### الجمهور {#22-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#22-what-you-need-to-know}

<img title="حلقة DevOps" alt="DevOps Loop" class="img-right" align="right" width="40%" src="/img/devops-loop.png"></img>

- عند كتابة الكود لا تكتفِ بمحرر نصوص بسيط، بل استخدم محرر أكواد احترافياً (أو IDE).
- ترفع أدوات التطوير الإنتاجية وتنظم العمل وتحسن جودة الكود عبر تمييز الصياغة والإكمال التلقائي والتنقل والتصحيح.
- ستتعرّف خلال الخارطة على أدوات إضافية تساعدك في عملك اليومي.

### المصادر {#22-resources}

- [Visual Studio Code](https://code.visualstudio.com/): محرر الأكواد الرئيسي المستخدم في هذه الخارطة.
- [Getting Started with Python in VS Code](https://code.visualstudio.com/docs/python/python-tutorial)
- [Python extension for Visual Studio Code](https://marketplace.visualstudio.com/items?itemName=ms-python.python)

</SectionAccordion>

<SectionAccordion sectionId="sec-2-3" anchorId="23-code---git-basics" title="2.3 البرمجة — أساسيات Git" defaultOpen={false}>

## 2.3 البرمجة — أساسيات Git {#23-code---git-basics}

### الجمهور {#23-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#23-what-you-need-to-know}

- عند كتابة الكود تحتاج إلى حفظه في مكان آمن باستخدام نظام إدارة الشيفرة المصدرية (SCM).
- من أشهرها [Git](https://git-scm.com/) المستخدم على نطاق واسع عبر منصات مثل GitHub وGitLab.
- يجب فهم أساسيات Git مثل repository وbranch وpull وpush وcommit لأنها جزء من عملك اليومي.
- فهم Git أساسي أيضاً لسير عمل لاحق مثل `GitOps` حيث يصبح Git مصدر الحقيقة الوحيد.

### المصادر {#23-resources}

- [Git, The simple guide](https://rogerdudler.github.io/git-guide/)
- [Git cheat sheet](https://rogerdudler.github.io/git-guide/files/git_cheat_sheet.pdf)
- [Getting Git right - Atlassian](https://www.atlassian.com/git)

</SectionAccordion>

<SectionAccordion sectionId="sec-2-4" anchorId="24-operating-system---linux-fundamentals" title="2.4 نظام التشغيل — أساسيات Linux" defaultOpen={false}>

## 2.4 نظام التشغيل — أساسيات Linux {#24-operating-system---linux-fundamentals}

<img class="img-right" align="right" width="25%" src="/img/topics/operating-system.png"></img>

### الجمهور {#24-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#24-what-you-need-to-know}

- في عالم الخوادم يهيمن Linux على السوق، لذا لا غنى عنه لمهندس DevOps.
- لـ Linux عائلتان رئيسيتان: Debian/Ubuntu وRed Hat/CentOS؛ يُفضَّل التمسك بواحدة في البداية.
- حتى مع وجود واجهة رسومية، تذكّر دائماً: `الطرفية صديقك (The Terminal Is Your Friend)`!
- كبداية يجب معرفة `هيكل المجلدات (Directory Structure)` و`الصلاحيات (Permissions)` و`عمليات سطر الأوامر`.

### المصادر {#24-resources}

- [Introduction to Linux - LinuxFoundationX](https://www.edx.org/learn/linux/the-linux-foundation-introduction-to-linux)
- [Introduction to Linux - Chapters 1-6 - freeCodeCamp](https://www.freecodecamp.org/news/introduction-to-linux/)

</SectionAccordion>

<SectionAccordion sectionId="sec-2-5" anchorId="25-operating-system---common-tools-and-commands" title="2.5 نظام التشغيل — الأدوات والأوامر الشائعة" defaultOpen={false}>

## 2.5 نظام التشغيل — الأدوات والأوامر الشائعة {#25-operating-system---common-tools-and-commands}

### الجمهور {#25-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#25-what-you-need-to-know}

- قوة Linux تكمن في الطرفية التي ستستخدمها يومياً.
- أتقن الأدوات الأساسية مثل `echo` و`vim` و`grep` و`find` و`top` و`cut` و`sort` و`uniq` و`less` و`head` و`tail`.
- لا تحتاج إلى حفظ كل الخيارات عن ظهر قلب، بل فكّر «ما الأداة المناسبة لهذه المهمة؟» ثم راجع توثيقها.

### المصادر {#25-resources}

- [Introduction to Linux - Chapter 7 - freeCodeCamp](https://www.freecodecamp.org/news/introduction-to-linux/#chapter-7-command-line-operations)
- [Top 50+ Linux Commands You MUST Know - DigitalOcean](https://www.digitalocean.com/community/tutorials/linux-commands)
- [20 Linux commands every sysadmin should know - Opensource.com](https://opensource.com/article/17/7/20-sysadmin-commands)

</SectionAccordion>

<SectionAccordion sectionId="sec-2-6" anchorId="26-operating-system---bash-scripting-basics" title="2.6 نظام التشغيل — أساسيات برمجة Bash" defaultOpen={false}>

## 2.6 نظام التشغيل — أساسيات برمجة Bash {#26-operating-system---bash-scripting-basics}

### الجمهور {#26-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#26-w6at-you-need-to-know}

- يتيح لك Linux أتمتة المهام بربط الأوامر معاً داخل سكربتات Shell مع شروط `if` وحلقات تكرار ودوال مساعدة.
- حتى مع إتقانك للغة مثل Python ستحتاج سكربتات Shell باستمرار، وتعد `Bash` الأكثر شيوعاً.

### المصادر {#26-resources}

- [Bash Track - Exercism](https://exercism.org/tracks/bash)
- [Bash Scripting Tutorial – Linux Shell Script and Command Line for Beginners - freeCodeCamp](https://www.freecodecamp.org/news/bash-scripting-tutorial-linux-shell-script-and-command-line-for-beginners/)
- [How to Write a Bash Script - A Simple Bash Scripting Tutorial - DataCamp](https://www.datacamp.com/tutorial/how-to-write-bash-script-tutorial)

</SectionAccordion>

<SectionAccordion sectionId="sec-2-7" anchorId="27-containers---docker-fundamentals" title="2.7 الحاويات — أساسيات Docker" defaultOpen={false}>

## 2.7 الحاويات — أساسيات Docker {#27-containers---docker-fundamentals}

<img class="img-right" align="right" width="25%" src="/img/topics/containers.png"></img>

### الجمهور {#27-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#27-what-you-need-to-know}

- أصبحت الحاويات معيار الصناعة منذ ظهور Docker، ولم يعد تحويل التطبيق إلى حاوية خياراً بل ضرورة من اليوم الأول.
- افهم سبب اختراع الحاويات والمشكلة التي تحلها، وعلاقتها بـ Kubernetes في الوحدات القادمة.
- من الضروري التمييز بدقة بين `Dockerfile` و`Docker image` و`Docker container`.

<p align="center">
  <img title="النظام والحاويات والكود" alt="System, Containers, and Code" border="0" width="90%" src="/img/system-container-code.png"/>
</p>

### المصادر {#27-resources}

- [Get started guide - Docker Docs](https://docs.docker.com/get-started/)
- [Learn Docker in 2 Hours - KodeKloud](https://www.youtube.com/watch?v=zJ6WbK9zFpI)

</SectionAccordion>

<SectionAccordion sectionId="sec-2-8" anchorId="28-containers---docker-cli-basics" title="2.8 الحاويات — أساسيات Docker CLI" defaultOpen={false}>

## 2.8 الحاويات — أساسيات Docker CLI {#28-containers---docker-cli-basics}

### الجمهور {#28-audience}

<TargetAudience roles={['devops', 'software']} />

### ما تحتاج معرفته {#28-what-you-need-to-know}

- تعوّد على التعامل مع سطر أوامر Docker CLI لإنشاء وتشغيل وإيقاف وحذف الحاويات.
- لن نغطي Docker Compose في هذه الخارطة لأن تركيزنا في التنسيق سيكون على Kubernetes (وإن احتجته فاستخدم `docker compose` V2 المدمج).

### المصادر {#28-resources}

- [Use the Docker command line - Docker Docs](https://docs.docker.com/engine/reference/commandline/cli/)
- [CLI Cheat Sheet - Docker Docs](https://docs.docker.com/get-started/docker_cheatsheet.pdf)
- [21 Essential Commands Every Docker User Should Know - Linux Handbook](https://linuxhandbook.com/essential-docker-commands/)

</SectionAccordion>

<ModuleGateSection
  kind="quiz"
  gateId="quiz-m2"
  anchorId="quiz"
  title="اختبار الوحدة 2"
  subtitle="أكمل واجتز اختبار الوحدة بعد إنهاء جميع الأقسام الرسمية (2.1–2.8)."
>

## اختبار الوحدة 2 {#quiz}

<Quiz data={QuizData}/>

</ModuleGateSection>

<ModuleGateSection
  kind="interview"
  gateId="interview-m2"
  anchorId="interview-questions"
  title="أسئلة المقابلة"
  subtitle="راجع وتدرّب على جميع أسئلة المقابلة الرسمية بعد اجتياز اختبار الوحدة."
>

## أسئلة المقابلة {#interview-questions}

راجع أسئلة المقابلة المرتبطة بـ [الوحدة 2](../../interview/common-questions#module-2).

</ModuleGateSection>

<ModuleGateSection
  kind="hivebox"
  gateId="hivebox-phase-2"
  anchorId="hands-on"
  title="التطبيق العملي — HiveBox المرحلة 2"
  subtitle="يتطلب تأكيداً صريحاً مع أدلة المشروع ومراجعته — ولا يُغلق تلقائياً من قضايا أو مهام GitHub."
>

## التطبيق العملي — HiveBox المرحلة 2 {#hands-on}

اتبع التعليمات في [مشروع HiveBox المرحلة 2](../../projects/hivebox#phase-2).

</ModuleGateSection>

<SupportingActivitiesDrawer moduleNum={2} title="أنشطة وامتدادات SRE Dev الداعمة للوحدة 2">

## امتداد SRE Dev — الأسس التشغيلية، الأمن، وسيناريوهات الأعطال {#sre-dev-module-02}

<p><SourceBadge type="extension" /> <StatusBadge status="In Progress" /></p>

> **المتطلبات المسبقة وحاجز النطاق (الوحدة 2 الرشيقة):** **المتطلبات المسبقة:** `الوحدة 1` + الوصول إلى جهاز Linux/RHEL وبيئة تشغيل حاويات. يعزز هذا الامتداد جوهر **البرمجة (40%) · نظام التشغيل (40%) · الحاويات (20%)** **دون** إثقال الوحدة 2 بـ `Nginx` أو `قواعد البيانات` أو `OOP/DSA` أو `Docker Compose` أو تفاصيل Kubernetes (`Nginx` و`قواعد البيانات` تنتقل للوحدتين 3–4 عند وجود REST APIs).

**آخر خط أساس موثق (`2026-12-14`):** الوحدة 2 بحالة **قيد التنفيذ** (`111/111` موضوعاً فرعياً تمت دراستها، و`2/8` أقسام رسمية مكتملة/مراجعة: `2.2` و`2.3`). كل من **HiveBox المرحلة 2** (`v0.0.1` CLI) و**المختبر العملي المتكامل لمكتبات Python للـ DevOps** (`os, json, subprocess, requests` بتاريخ `2026-12-13`) **مكتملان**، بينما تبقى مراجعة عزل `venv/pip` وأقسام `2.1` و`2.4–2.8` والاختبار والمقابلة مفتوحة.

---

### أ. أساسيات API وHTTP وDNS والنموذج الذهني للـ APIs قبل السحابة {#sre-dev-api}
- **مسار الطلب:** تطبيق العميل -> استعلام DNS -> مصافحة TCP/TLS -> طلب HTTP (`Method`, `Headers`, `Body`, `Auth/Bearer Token`) -> الخادم الخلفي -> استجابة HTTP (`2xx/3xx/4xx/5xx`) + حمولة JSON.
- **الـ APIs قبل السحابة (`مفاهيمي`):** إدراك أن لوحات السحابة وCLI (`aws`) وSDKs هي في جوهرها عملاء HTTP API مصادَقون.
- **عادات الموثوقية:** تعيين قيم `timeout` صريحة دائماً، وفحص رموز الحالة وهياكل JSON قبل استخدامها، وفهم إعادة المحاولة مع التراجع الأسي (`exponential backoff`).

<HttpRequestFlowDiagram />

---

### ب. التكامل التشغيلي بـ Python ومحو الأمية الهندسية {#sre-dev-python}
- **مكتبات Python التشغيلية (`venv`, `pip`, `json`, `requests`, `os`, `subprocess`):** عزل الاعتماديات بـ `venv`، تحليل والتحقق من JSON بأمان، قراءة الأسرار من متغيرات البيئة (لا في الكود أبداً)، استدعاء الأوامر الخارجية بقوائم (`subprocess.run([...])`) لتجنب حقن الصدفة، وإرجاع رموز خروج ذات معنى.
- **قراءة الكود والربط بين النظام والحاويات:** تتبع سكربتات Python/Bash غير المألوفة، مراجعة الفروقات بعناية، وربط عمليات Linux وأنظمة الملفات (`df -i`) و`namespaces`/`cgroups` بالحاويات («كل حاوية هي عملية Linux معزولة»).

---

### ج. سيناريوهات Linux والشبكات التشغيلية (استكشاف الأعطال + RCA) {#sre-dev-linux-rca}

لا تتدرب على أوامر CLI بمعزل عن السياق؛ أثبت تشخيصاً منهجياً (`العرض -> الإشارات/السجلات -> السبب الجذري -> الإصلاح -> التحقق`) لهذه الأعطال الواقعية الثمانية:

| السيناريو | إشارات التشخيص الأولية | السبب الجذري وبؤرة التحقق |
| --- | --- | --- |
| **1. فشل بدء خدمة `systemd`** | `systemctl status <svc>`, `journalctl -u <svc> -xe` | خطأ في `ExecStart`/ملف الوحدة، ملف بيئة مفقود، تعارض صلاحيات أو منفذ |
| **2. ارتفاع غير طبيعي في CPU أو الذاكرة** | `top` / `htop`, `ps aux --sort=-%mem`, `free -m`, `dmesg` (OOM) | حلقة شاذة، تسرب ذاكرة، مقابض ملفات غير مغلقة |
| **3. وصول امتلاء القرص إلى `100%`** | `df -h`, `df -i` (inodes), `du -sh /*`, `lsof +L1` | سجلات غير مدوّرة، ملفات محذوفة مفتوحة لدى PID، نفاد مساحة LVM/XFS |
| **4. فشل تحليل أسماء DNS** | `dig`, `getent hosts`, `/etc/resolv.conf` | خادم DNS مفقود، نطاق بحث معطوب، مهلة المزود |
| **5. منفذ الخدمة لا يستمع** | `ss -tulpn`, قواعد جدار الحماية (`firewall-cmd`) | مربوط على `127.0.0.1` بدلاً من `0.0.0.0`، تعطل الخدمة، حظر المنفذ |
| **6. تعذر وصول التطبيق لقاعدة البيانات** | فحص الشبكة (`ss`/`nc`)، فحص DNS، سجلات التطبيق | منفذ/مضيف خاطئ، نقص بيانات اتصال DB، قاعدة أمن/جدار حماية |
| **7. خطأ `Permission Denied`** | `ls -la`, `id`, `namei -l <path>`, فحوصات SELinux/ACL | ملكية UID/GID خاطئة، غياب بت التنفيذ للمجلدات، سياق مقيد |
| **8. فشل صامت لسكربت Bash / رمز خروج خاطئ** | `$?`, `set -euo pipefail`, `trap`, المتغيرات المقتبسة | فشل أنبوب غير مفحوص، مسافات غير مقتبسة، إخفاء الخطأ بالخروج `0` |

---

### د. الأمن التشغيلي منذ اليوم الأول {#sre-dev-security}
- **لا تودع أسراراً في Git أبداً:** احتفظ بمفاتيح API والتوكنات في `.env` (المتجاهل في Git) أو متغيرات بيئة التشغيل.
- **أقل صلاحية وصلاحيات Linux:** تجنب اختصارات `chmod 777`.
- **أمان أوامر الذكاء الاصطناعي:** دقق كل أمر Shell مولد بالذكاء الاصطناعي (خاصة `rm`, `chown`, `chmod`, `sudo`, جدار الحماية) قبل تنفيذه.

---

### هـ. محو الأمية الأولي للذكاء الاصطناعي (مفاهيم فقط) {#e-introductory-ai-literacy-concepts-only}
- فهم المصطلحات الأساسية بدقة: **Model** و**Prompt** و**Token** و**Inference** و**Context Window** و**Output Uncertainty / Hallucination**.

---

### و. حالة الوحدة 2 وتسلسل الإغلاق والمشروع المصغر المحدود (`2026-12-12`) {#f-module-2-status-closure-sequence--bounded-project-2026-12-12}

> **حدود صارمة بين المسار أ والمسار ب (`تصحيح v3`):** تنتمي العناصر الموسومة بـ **رسمي** (`2.1–2.8`، الاختبار الرسمي، HiveBox المرحلة 2 CLI، أسئلة المقابلة) إلى الخارطة الأصلية (`Track A`). أما **`المسار ب`** (`استذكار مكتبات Python 6`، `8 سيناريوهات RCA`، `سكربت فحص الصحة بـ Bash`، `Python System Inspector`) فهي متطلباتنا الهندسية الداخلية المطلوبة لاجتياز **[بوابة Gate R0](/sre-dev/career-readiness)** دون نسبتها للوحدة 2 الرسمية.

| الموضوع / مسار العمل | تصنيف المسار | العمق (`L1–L6`) | حالة المتعلم | الأدلة / الفجوة المتبقية |
| --- | --- | --- | --- | --- |
| أساسيات Python (`14/14` موضوعاً) | المسار أ (رسمي) | `L2–L3` | `Studied` | `14/14` تمت دراستها؛ تحتاج تقييماً تكيفياً (≥90%) ومراجعة مستقلة |
| **الدراسة النظرية لمكتبات Python للـ DevOps** (`os, json, subprocess, requests`) | المسار ب (غير رسمي) | `L2` | `Completed` | أُغلقت الدراسة النظرية بتاريخ `2026-12-12` |
| **المختبر العملي المتكامل لمكتبات Python** (`os, json, subprocess, requests`) | المسار ب (غير رسمي) | `L3` | `Completed` | مكتمل `2026-12-13` (`10/10 unittest`, HTTP 200) — لا يدّعي إتقان `venv/pip` منفصلاً |
| أدوات التطوير (`10/10`) وGit (`18/18`) | المسار أ (رسمي) | `L3` | `Completed` | موثق عبر تفرع HiveBox وطلبات PR (`2/8` أقسام رسمية مكتملة) |
| أساسيات Linux (`13/13` موضوعاً) | المسار أ (رسمي) | `L3–L4` | `Studied` | `13/13` تمت دراستها؛ بانتظار التقييم التكيفي (≥90%) والمراجعة |
| أدوات Linux (`14/14`) و8 سيناريوهات RCA | المسار أ + المسار ب | `L4` | `Studied` / `Needs Review` | `14/14` تمت دراستها؛ بانتظار التقييم التكيفي + تدريبات 8 RCA |
| أساسيات Bash (`15/15` موضوعاً) | المسار أ (رسمي) | `L3` | `Studied` | `15/15` تمت دراستها؛ بانتظار التقييم التكيفي ومراجعة Shell Scripts |
| **سكربت فحص الصحة بـ Bash على RHEL** | **المسار ب (ممارسة مطلوبة — غير رسمي)** | `L3–L4` | `Not Started` | **ممارسة تشغيلية داخلية (ليست بوابة رسمية للوحدة 2 أو HiveBox المرحلة 2)** |
| أساسيات Docker (`16/16`) وDocker CLI (`11/11`) | المسار أ (رسمي) | `L2–L3` | `Studied` | `27/27` تمت دراستها + تشغيل HiveBox CLI؛ بانتظار المراجعة (Compose مستبعد) |
| محو الأمية الأولي لـ AI (مفاهيم فقط) | المسار ب | `L1` | `Not Started` | مفاهيم Prompt/Token/Hallucination ومراجعة أوامر Shell سطراً بسطر |
| الاختبار والمقابلة + محاكاة Gate R0 | المسار أ + Gate R0 | `L4` | `Not Started` | بوابة التحقق النهائية قبل الوحدة 3 وإطلاق `ATS CV v0.5` |

#### المشروع المصغر المحدود (المسار ب): `Python System Inspector` {#bounded-mini-project-after-core-closure-checks---track-b-python-system-inspector}
- جمع إشارات صحة نظام RHEL بأمان باستخدام `os` / `subprocess` (دون دمج نصي غير آمن للأوامر).
- استعلام JSON API عام عبر `requests` مع مهلة صريحة، فحص الحالة، التحقق من الحقول المفقودة، وإعادة المحاولة الآمنة.
- تحميل الإعدادات من متغيرات البيئة، وإصدار سجلات واضحة ورموز خروج صحيحة، وكتابة اختبارات وحدة لحالات النجاح والفشل قبل **[Gate R0](/sre-dev/career-readiness)**.

</SupportingActivitiesDrawer>
