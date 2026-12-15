---
title: "المشروع الشامل: HiveBox"
sidebar_label: "⭐ HiveBox"
sidebar_position: 1
description: "مشروع تطبيقي صناعي متدرج من البداية للنهاية لتعلم DevOps بالممارسة العملية"
image: /img/projects/hivebox-devops-end-to-end-project.png
toc_max_heading_level: 2
tags:
  - End-to-End Project
  - Full Project
  - Hands-on
  - Project
keywords:
  - End-to-End Project
  - Full Project
  - Hands-on
  - Project
---

<p align="center">
  <img class="page-cover-image" title="وحدات خارطة DevOps الديناميكية" alt="Dynamic DevOps Roadmap Modules" border="0" src="/img/projects/hivebox-devops-end-to-end-project.png" />
</p>

يحب الجميع العسل تقريباً، ونحن في [DevOps Hive](https://devopshive.com/) نقدّر دور النحل الحيوي للكوكب! ولذلك فإن مشروعنا العملي الرئيسي في هذه الخارطة مخصص للنحل.

في هذا المشروع الشامل سنوظف التقنية والبرمجيات مفتوحة المصدر لبناء API يتتبع بيانات الحساسات البيئية من [openSenseMap](https://opensensemap.org/). وتغطي فيه إنتاج البرمجيات، التخطيط الرشيق، ضمان الجودة، البرمجة، نظام التشغيل، حاويات Docker، Kubernetes والسحابة، المراقبة، CI/CD، والأتمتة وIaC.

:::tip
إذا كنت تبحث عن الخارطة الكاملة شاملةً هذا المشروع، ارجع إلى [صفحة البداية](../../getting-started).
:::

---

## المنهجية {#approach}

<p align="center">
  <img alt="نظرة عامة على مشروع HiveBox" border="0" width="90%" src={require('@site/docs/projects/hivebox/hivebox-project-overview.png').default} />
</p>

يتبع المشروع عقلية MVP الديناميكية نفسها عبر أسلوب `التعلم بالممارسة (Learning by Doing)`، ويعمل بأفضل صورة في وضع `المزاوجة (Pairing)` مع مرشد أو بالرجوع للوحدة المقابلة.

:::note
كل مرحلة من المشروع مرتبطة بالوحدة المقابلة في الخارطة، لكنها أيضاً **مستقلة** ويمكنك تنفيذها متى امتلكت المعرفة المطلوبة.
:::

:::danger
تذكّر أن الهدف هو فهم المشكلات وحلولها وفق أفضل ممارسات DevOps، لا مجرد تنفيذ الخطوات آلياً!
:::

## الهدف {#goal}

<p align="center">
  <a target="_blank" href="/img/hivebox-architecture.gif">
    <img alt="معمارية HiveBox" border="0" src={require('@site/docs/projects/hivebox/hivebox-architecture.png').default} width="60%" />
  </a>
  <br/>
  يهدف المشروع لبناء نظام حقيقي من الكود إلى البنية التحتية على مراحل تكرارية
  <a target="_blank" href="/img/hivebox-architecture.gif">
    ⭐ اضغط على المخطط لرؤيته متحركاً ⭐
  </a>
</p>

هدف المشروع بناء RESTful API قابل للتوسع حول [openSenseMap](https://opensensemap.org/) لمساعدة مربي النحل بمخرجات JSON، بدءاً بتطبيق بسيط وصولاً إلى معالجة آلاف الطلبات في الثانية مع حساب تكلفة كل قرار.

---

## المرحلة 1 {#phase-1}

وحدة الخارطة: [مرحباً بك في عالم DevOps](../../foundations/module-01)

<p align="center">
  <a href={require('@site/docs/projects/hivebox/hivebox-architecture-phase-01.png').default}>
    <img alt="معمارية HiveBox - المرحلة 1" border="0" src={require('@site/docs/projects/hivebox/hivebox-architecture-phase-01.png').default} width="60%" />
  </a>
</p>

### 1.1 الانطلاق {#11-kickoff}
- افهم دورك في الفريق واختر منهجية Agile (يوصى بـ Kanban) وتجنب [تمدد النطاق](https://www.pmi.org/learning/library/top-five-causes-scope-creep-6675) وطبق **Make it work, make it right, make it fast**!

### 1.2 الإعداد {#12-preparation}
- أنشئ حساب GitHub، واعمل [Fork لمستودع HiveBox](https://github.com/DevOpsHiveHQ/devops-hands-on-project-hivebox/fork)، وأنشئ لوحة `Kanban`، وقدّم كل مرحلة عبر Pull Request لفرع `main` دون دفع مباشر.
- اختر 3 معرفات senseBox متجاورة من [openSenseMap](https://opensensemap.org/) (مثلاً `5eba5fbad46fb8001b799786` و`5c21ff8f919bf8001adf2488` و`5ade1acf223bd80019a1011c`).

---

## المرحلة 2 {#phase-2}

وحدة الخارطة: [الأساسيات — جوهر DevOps](../../foundations/module-02)

<p align="center">
  <a href={require('@site/docs/projects/hivebox/hivebox-architecture-phase-02.png').default}>
    <img alt="معمارية HiveBox - المرحلة 2" border="0" src={require('@site/docs/projects/hivebox/hivebox-architecture-phase-02.png').default} width="60%" />
  </a>
</p>

- **الأدوات:** Git، VS Code، Docker.
- **الكود:** باستخدام [Semantic Versioning](https://semver.org/) `v0.0.1` أنشئ دالة تطبع إصدار التطبيق الحالي ثم تخرج.
- **الحاويات والاختبار:** أنشئ `Dockerfile`، وابنِ الصورة وشغّلها محلياً وتأكد من طباعة القيمة الصحيحة، ووثّق طريقة الاختبار.

---

## المرحلة 3 {#phase-3}

وحدة الخارطة: [البداية — وضع الأساس](../../foundations/module-03)

<p align="center">
  <a href={require('@site/docs/projects/hivebox/hivebox-architecture-phase-03.png').default}>
    <img alt="معمارية HiveBox - المرحلة 3" border="0" src={require('@site/docs/projects/hivebox/hivebox-architecture-phase-03.png').default} width="60%" />
  </a>
</p>

- **الأدوات:** [Hadolint](https://github.com/hadolint/hadolint) و[Pylint](https://pypi.org/project/pylint/).
- **الكود والاختبارات:** استخدم [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)، ونفّذ نقاط النهاية `/version` و`/temperature` (متوسط حرارة الحساسات الأحدث من ساعة) عبر Flask أو [FastAPI](https://fastapi.tiangolo.com/tutorial/first-steps/) مع اختبارات وحدة.
- **الحاويات وCI:** طبّق أفضل ممارسات Docker وأنشئ GitHub Actions CI للتدقيق والبناء والاختبار و[OpenSSF Scorecard](https://securityscorecards.dev/#using-the-github-action).

---

## المرحلة 4 {#phase-4}

وحدة الخارطة: [التوسع — بناء الهيكل](../../foundations/module-04)

<p align="center">
  <a href={require('@site/docs/projects/hivebox/hivebox-architecture-phase-04.png').default}>
    <img alt="معمارية HiveBox - المرحلة 4" border="0" src={require('@site/docs/projects/hivebox/hivebox-architecture-phase-04.png').default} width="60%" />
  </a>
</p>

- **الأدوات:** Kind، Kubectl.
- **المتطلبات:** تهيئة الحساسات بمتغيرات البيئة، نقطة `/metrics` لـ Prometheus، حقل `"status"` في `/temperature` (`<10` Too Cold، `11-36` Good، `>37` Too Hot)، واختبارات التكامل.
- **Kubernetes وCI/CD:** إعداد Kind مع Ingress-Nginx وملفات K8s، وتشغيل SonarQube/Semgrep وTerrascan في CI، وخط CD يدفع الصور بإصدارات إلى GHCR.

---

## المرحلة 5 {#phase-5}

وحدة الخارطة: [التحول — إتمام البنية](../../foundations/module-05)

<p align="center">
  <a href={require('@site/docs/projects/hivebox/hivebox-architecture-phase-05.png').default}>
    <img alt="معمارية HiveBox - المرحلة 5" border="0" src={require('@site/docs/projects/hivebox/hivebox-architecture-phase-05.png').default} width="60%" />
  </a>
</p>

- إضافة طبقة الكاش [Valkey](https://github.com/valkey-io/valkey) (دورة 5 دقائق) وطبقة التخزين [MinIO](https://min.io/) المتوافق مع S3، ونقاط `/cache` و`/store` و`/readyz` (تُرجع 200 إلا إذا تعذر الوصول لـ 50%+1 من الحساسات أو تقادم الكاش/التخزين أكثر من دورتين).
- إنشاء Helm chart وKustomize، وتكوين readiness probe على `/readyz`، ونشر Grafana Agent/Loki، وبناء العنقود بـ Terraform (سحابة مجانية أو [Floci](https://github.com/floci-io/floci)) مع اختبارات End-to-End عبر [Venom](https://github.com/ovh/venom).

---

## المرحلة 6 {#phase-6}

وحدة الخارطة: [التحسين — الاستمرار في التطوير](../../foundations/module-06)

<p align="center">
  <a href={require('@site/docs/projects/hivebox/hivebox-architecture-phase-06.png').default}>
    <img alt="معمارية HiveBox - المرحلة 6" border="0" src={require('@site/docs/projects/hivebox/hivebox-architecture-phase-06.png').default} width="60%" />
  </a>
</p>

تحسينات حرة موصى بها: النشر التصريحي عبر [Argo CD](https://argo-cd.readthedocs.io/en/stable/getting_started/)، إعداد DNS ([ExternalDNS](https://kubernetes-sigs.github.io/external-dns/)) والشهادات ([Cert-Manager](https://cert-manager.io/))، أتمتة التحديثات بـ [Dependabot](https://docs.github.com/en/code-security/getting-started/dependabot-quickstart-guide)، سياسات [Kyverno](https://kyverno.io/)، وبيئات متعددة بـ Terraform وKustomize.

---

## المرحلة 7 {#phase-7}

وحدة الخارطة: [مشروع التخرج](../../foundations/module-07)

<p align="center">
  <a href={require('@site/docs/projects/hivebox/hivebox-architecture-phase-07.png').default}>
    <img alt="معمارية HiveBox - المرحلة 7" border="0" src={require('@site/docs/projects/hivebox/hivebox-architecture-phase-07.png').default} width="60%" />
  </a>
</p>

في هذه المرحلة تصمم وتنفذ مشروعك المستقل المشابه لـ HiveBox بفكرة وحزمة تقنية من اختيارك. راجع صفحة [مشروع التخرج](../../foundations/module-07) لمزيد من التفاصيل.
