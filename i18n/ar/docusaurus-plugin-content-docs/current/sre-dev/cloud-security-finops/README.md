---
title: "أمن السحابة وهندسة FinOps"
sidebar_label: "أمن السحابة وFinOps"
sidebar_position: 8
description: "معمارية أمن السحابة، هوية الثقة الصفرية، دفاع سلسلة التوريد، حواجز قبول Kubernetes، وهندسة ضبط التكلفة FinOps من الأساسيات حتى بنية AI."
toc_max_heading_level: 3
---

import {SourceBadge} from '@site/src/components/SreDev/Badges';
import {getCloudSecurityFinOpsMatrix} from '@site/src/data/sreDevData';

<p><SourceBadge type="extension" /></p>

> **الواقع الإمبريقي (عينة `2026-12-12`):** ظهر الأمن وIAM والأسرار في **`84.4%` من إعلانات DevOps** و**`90.0%` من إعلانات Platform** عالمياً (`57.8%` أمن سلسلة التوريد في مستوى Staff+)؛ ووصل FinOps وضبط التكلفة إلى **`25.0%` في البنية التحتية للذكاء الاصطناعي**. الأمن وFinOps ركيزتان تشغيليتان مستمرتان وليستا إضافة متأخرة.

---

## 1. مصفوفة حواجز الأمن وFinOps المتكاملة {#1-integrated-security--finops-guardrails-matrix}

<div className="sre-table-wrap">
  <table className="sre-table">
    <thead>
      <tr>
        <th>الركيزة</th>
        <th>مرحلة التقديم</th>
        <th>الضوابط والأدوات الإلزامية</th>
        <th>العطل / الإساءة الممنوعة</th>
        <th>بوابة التحقق (نجاح / فشل)</th>
      </tr>
    </thead>
    <tbody>
      {getCloudSecurityFinOpsMatrix('ar').map((row) => (
        <tr key={row.pillar}>
          <td><strong>{row.pillar}</strong></td>
          <td><code>{row.stageIntroduced}</code></td>
          <td>{row.controlsAndTools}</td>
          <td className="sre-caveat">{row.failureOrAbusePrevented}</td>
          <td>{row.verificationGate}</td>
        </tr>
      ))}
    </tbody>
  </table>
</div>

---

## 2. حوكمة مختبرات السحابة الواعية بالتكلفة من 6 نقاط (`M4 -> M7 -> AI Infra`) {#2-six-point-cost-aware-cloud-lab-governance-m4---m7---ai-infra}
1. **جرد الموارد:** اذكر كل مكون خاضع للفوترة قبل تنفيذ `apply` (`VPC`, `NAT Gateway`, `ALB/NLB`, `EBS`, `عقد EKS`, `أجهزة GPU`).
2. **تقدير تكلفة الوحدة:** حدّد الرسوم المتكررة الصامتة مسبقاً (بوابات `NAT` أو موازنات الأحمال أو عناوين Elastic IPs الخاملة).
3. **فحص الفوترة عند الخمول:** تحقق مما إذا كانت الرسوم تتوقف عند تحجيم الـ Pods أو العنقود إلى الصفر.
4. **التحقق من الهدم النظيف:** اختبر `terraform destroy` أو حذف العنقود **وافحص لوحة/CLI السحابة** للتأكد من صفر موارد يتيمة.
5. **تنبيهات الفوترة الإلزامية:** فعّل عتبات ميزانية `$1` / `$5` / `$10` قبل أي تجربة سحابية.
6. **البدائل الأرخص المتكافئة:** نفّذ دورات التغذية الراجعة اليومية السريعة على `Kind` محلياً قبل التحقق السحابي.

---

## 3. تدفق التحقق من سلسلة التوريد (`صفر اختصارات`) {#3-supply-chain-verification-flow-zero-shortcuts}
1. **الكود وGit:** صفر أسرار مودعة (`gitleaks` يفحص فروقات PR والتاريخ) + التزامات موقعة + `Dependabot`.
2. **البناء والحاويات:** بيئة تشغيل مصغرة/distroless غير جذرية (`non-root`)، تثبيت SHAs، و**`Trivy fs` + `Trivy image`** يفشلان عند وجود ثغرات `CRITICAL` قابلة للإصلاح.
3. **توثيق المخرجات والقبول:** توليد **SBOM**، وتوقيع مخرجات OCI عبر **`Sigstore Cosign`** بدون مفاتيح، وفرض **`Kyverno` + `Trivy config`** في Kubernetes قبل جدولة أي Pod.
