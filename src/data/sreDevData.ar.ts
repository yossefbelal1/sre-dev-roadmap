import type {
  AiInfraStageItem,
  CapabilityLevel,
  CareerDifferentiationItem,
  CloudSecFinOpsItem,
  CompetencyTier,
  DimensionStatusItem,
  DomainAuditSpec,
  EffortBreakdownItem,
  EngineeringDepthScaleItem,
  EvidenceGateItem,
  HiveBoxPhaseSpec,
  LearningDepth,
  MarketMobilityTrackItem,
  Module2TopicItem,
  PrerequisiteSequenceRule,
  ProgressStatus,
  RoadmapTrack,
  SequencePlacementTag,
  SkillDistributionItem,
  SourceType,
  SprintClosureItem,
  TopTierCompetencyItem,
} from './sreDevData';

export const GOVERNING_STANDARD_AR =
  'لا يُقاس النجاح بعدد التقنيات التي تمت مشاهدتها أو سردها، بل بالقدرة على فهم الأنظمة وبنائها وتشغيلها وتأمينها واستكشاف أعطالها، وتبرير القرارات الهندسية، وإثبات كل ادعاء بأدلة قابلة للمراجعة.';

export const CAREER_SEQUENCE_DIRECTIVE_AR =
  'الهندسة الأساسية (الوحدات 1–7) ← الجاهزية الوظيفية (بوابات الأدلة) ← هندسة المنصات (Platform) ← قدرات SRE المتقدمة ← هندسة منصات الذكاء الاصطناعي ← معمارية البنية التحتية للذكاء الاصطناعي';

export const STATUS_LABELS_AR: Record<ProgressStatus, string> = {
  Completed: 'مكتمل',
  Reviewed: 'تمت المراجعة',
  'Quiz Completed': 'تم اجتياز الاختبار',
  Studied: 'تمت الدراسة',
  'In Progress': 'قيد التنفيذ',
  'Needs Review': 'يحتاج مراجعة',
  'Not Started': 'لم يبدأ',
  Blocked: 'متوقف',
  Planned: 'مخطط',
  'Not Applicable': 'غير منطبق',
};

export const SOURCE_LABELS_AR: Record<SourceType, string> = {
  original: 'المسار الأصلي',
  extension: 'امتداد SRE Dev',
  future: 'تخصص مستقبلي',
};

export const DEPTH_LABELS_AR: Record<LearningDepth, { short: string; full: string }> = {
  'Hands-on': { short: 'تطبيق عملي', full: 'تطبيق عملي (إثبات مطلوب)' },
  Understand: { short: 'فهم', full: 'فهم (مفاهيمي)' },
  Awareness: { short: 'إلمام فقط', full: 'إلمام فقط' },
  Deferred: { short: 'مؤجل', full: 'مؤجل (بعد الأساسيات)' },
};

export const TRACK_LABELS_AR: Record<RoadmapTrack | 'Post-Core Specialization', string> = {
  'Track A: Original Roadmap': 'المسار أ: خارطة الطريق الأصلية',
  'Track B: SRE Dev Extension': 'المسار ب: امتداد SRE Dev',
  'Post-Core Specialization': 'تخصص ما بعد الأساسيات',
};

export const CAPABILITY_LABELS_AR: Record<CapabilityLevel, string> = {
  Understand: 'فهم',
  Implement: 'تنفيذ',
  Operate: 'تشغيل',
  Troubleshoot: 'استكشاف الأعطال',
  Optimize: 'تحسين',
};

export const PLACEMENT_TAG_LABELS_AR: Record<SequencePlacementTag, string> = {
  'Learn Now': 'تعلّم الآن',
  'Introduce Conceptually': 'تقديم مفاهيمي',
  'Learn After Core': 'بعد الأساسيات',
  'Specialize Later': 'تخصص لاحقاً',
};

export const COMPETENCY_TIER_LABELS_AR: Record<CompetencyTier, string> = {
  'Essential Practical': 'عملي أساسي',
  Conceptual: 'مفاهيمي',
  'Advanced Awareness': 'إلمام متقدم',
  'Post-Roadmap': 'ما بعد الخارطة',
};

export const DOMAIN_LABELS_AR: Record<SkillDistributionItem['domain'], string> = {
  Platform: 'المنصات (Platform)',
  SRE: 'موثوقية الأنظمة (SRE)',
  'AI-Era': 'عصر الذكاء الاصطناعي',
  'AI Infra': 'بنية الذكاء الاصطناعي',
};

export const CLASSIFICATION_LABELS_AR: Record<Module2TopicItem['classification'], string> = {
  'Track A: Official Module 2': 'المسار أ: الوحدة 2 الرسمية',
  'Track B: Required SRE Dev Practice': 'المسار ب: ممارسة SRE Dev المطلوبة',
  'Track B: SRE Dev Extension': 'المسار ب: امتداد SRE Dev',
};

export const EXPERIENCE_SCOPE_LABELS_AR: Record<string, string> = {
  learning: 'تعلم',
  practical_implementation: 'تطبيق عملي',
  operational_experience: 'خبرة تشغيلية',
};

export const FIVE_DIMENSION_PROGRESS_MODEL_AR: DimensionStatusItem[] = [
  {
    dimension: '1. حالة محتوى الخارطة (الموقع فقط)',
    whatItMeasures: 'إضافات التوثيق والأدوات المدمجة في نسخة Docusaurus المحلية هذه',
    currentState:
      'تم P0 · تم P1-A (الوحدات M3–M4، الجاهزية الوظيفية/المنصات/عصر الذكاء الاصطناعي) · تم P1-B (M5–M7، HiveBox P5–7، التخرج، خريطة 9 مجالات) · تم P2 (مراحل بنية AI من A–D وأمن السحابة/FinOps)',
    strictRule:
      'اكتمال صفحات الموقع (P0/P1/P2) يثبت وجود المناهج ومعايير التقييم فقط — ولا يُغلق أبداً أي وحدة تعلم.',
  },
  {
    dimension: '2. تقدم التعلم (المسار أ — الخارطة الرسمية)',
    whatItMeasures: 'متطلبات Dynamic DevOps Roadmap الرسمية (الوحدات 1–7، الاختبارات الرسمية، HiveBox 1–7، المقابلات الرسمية)',
    currentState:
      'M1: مكتمل (7/7 رسمي، اختبار، مقابلة، مختبر، HiveBox P1) · M2: قيد التنفيذ (2/8 مراجعة، 8/8 دراسة، 111/111 موضوع فرعي) · M3–M7: لم يبدأ · HiveBox P2: مكتمل (CLI)',
    strictRule:
      'يُقاس حصرياً وفق مخرجات devopsroadmap.io الرسمية دون تحميل إضافات المسار ب كعوائق رسمية.',
  },
  {
    dimension: '3. الجاهزية الهندسية (المسار ب — معيار SRE Dev)',
    whatItMeasures: 'الامتدادات التشغيلية العملية (تدفق API/HTTP، مكتبات Python الست، 8 سيناريوهات RCA، بوابات gitleaks/Trivy، سجلات ADR، وتدريبات SRE)',
    currentState:
      'M1 امتداد 1.1: يحتاج مراجعة · M2 دراسة مكتبات Python: مكتمل · M2 المختبر العملي المتكامل: مكتمل (10/10 اختبارات؛ تشغيل سليم) · باقي تدريبات M2 التشغيلية: قيد التنفيذ · امتدادات M3–M7: لم تبدأ',
    strictRule:
      'تظل امتدادات المسار ب مستقلة عن إغلاق الوحدة الأصلية، بينما تتطلب الجاهزية الوظيفية الشخصية اجتياز المسار أ والمسار ب الأساسي معاً.',
  },
  {
    dimension: '4. إتقان المهارات والأدلة العملية',
    whatItMeasures: 'التنفيذ المستقل عبر: الفهم ← التنفيذ ← التشغيل ← استكشاف الأعطال ← التحسين',
    currentState: 'مخرجات موثقة فقط: طلبات دمج Git، سجلات CI، اختبارات pytest للفشل، ومخرجات RHEL LVM وDocker',
    strictRule: 'مشاهدة الفيديوهات أو قراءة الشروحات نشاط إدخال، وليس دليلاً على الإتقان المكتمل.',
  },
  {
    dimension: '5. الخبرة الإنتاجية الفعلية',
    whatItMeasures: 'تشغيل أنظمة حية بمستخدمين فعليين وحوادث واتفاقيات مستوى خدمة SLA وأثر تجاري',
    currentState: '0 سنوات (خط أساس لمشاريع المحفظة والمختبرات المنظمة)',
    strictRule: 'يُفصل صراحةً عن مشاريع المختبرات في كل سيرة ذاتية وملف LinkedIn وإجابة مقابلة.',
  },
];

export const CORE_MODULE_OVERRIDES_AR: Record<
  number,
  { title: string; evidenceSummary: string; caveat: string; nextAction: string }
> = {
  1: {
    title: 'الوحدة 1: مرحباً بك في عالم DevOps',
    evidenceSummary:
      'الوحدة 1 الأصلية مكتملة: الأقسام 1.1–1.7، اختبار الوحدة، أسئلة المقابلة، المختبر العملي لعصر الذكاء الاصطناعي، وHiveBox المرحلة 1.',
    caveat:
      'امتداد SRE Dev 1.1 لا يزال «يحتاج مراجعة» في المسار ب بشكل مستقل؛ وملاحظة حوكمة المستودع fork=false في HiveBox المرحلة 1 تبقى مستقلة دون حجب الوحدة 1.',
    nextAction:
      'أُغلقت الوحدة 1 الرسمية. أنهِ مراجعة التقييم التكيفي للامتداد 1.1 بالتوازي مع إغلاق الوحدة 2.',
  },
  2: {
    title: 'الوحدة 2: الأساسيات — جوهر DevOps',
    evidenceSummary:
      'متتبع المواضيع الفرعية: 111/111 مكتملة الدراسة عبر 2.1–2.8 (8/8 تمت دراستها، 2/8 مكتملة/مراجعة: 2.2 و2.3). دراسة ومختبر مكتبات Python العملية مكتملان (10/10 اختبارات)؛ وHiveBox المرحلة 2 CLI مكتمل.',
    caveat:
      'تغطية 111/111 موضوعاً فرعياً تعكس «الدراسة» فقط — لا الإتقان المستقل. تبقى التقييمات التكيفية للأقسام (2.1 و2.4–2.8)، الاختبار الرسمي، أسئلة المقابلة، وتدريبات RCA/Bash/Inspector مفتوحة.',
    nextAction:
      'تابع بمراجعة أساسيات Python (2.1) والاستذكار العملي، ثم أكمل مراجعات 2.4–2.8، وتدريبات المسار ب التشغيلية، وأخيراً الاختبار الرسمي وأسئلة المقابلة للوحدة 2.',
  },
  3: {
    title: 'الوحدة 3: البداية — وضع الأساس',
    evidenceSummary:
      'لم تبدأ في تقدم التعلم (أضاف P1-A إرشادات FastAPI/pytest وRuff وgitleaks وTrivy وADRs).',
    caveat: 'محجوبة خلف الإغلاق الموثق للوحدة 2 (المسار أ + المسار ب الأساسي).',
    nextAction: 'تبدأ فقط بعد اجتياز إثباتات إغلاق بوابة Gate R0 / الوحدة 2.',
  },
  4: {
    title: 'الوحدة 4: التوسع — بناء الهيكل',
    evidenceSummary:
      'لم تبدأ في تقدم التعلم (أضاف P1-A جسر الشبكات، تدريبات تصحيح K8s، قياس Prometheus/Grafana، فحص Trivy config، وقواعد الوعي بالتكلفة).',
    caveat: 'التعرض النظري السابق لـ AWS CLF-C02 لا يُحتسب كإتمام لشبكات السحابة أو Kubernetes في الوحدة 4.',
    nextAction: 'مجدولة بعد الوحدة 3 وHiveBox المرحلة 3 (بوابة Gate R1).',
  },
  5: {
    title: 'الوحدة 5: التحول — إتمام البنية',
    evidenceSummary:
      'لم تبدأ في تقدم التعلم (أضاف P1-B حالة Terraform البعيدة وخطة PR، ميزانية AWS، نقطة فحص /readyz المعتمدة على التبعيات، Loki+trace_id، وسجلات ADR #4–#5).',
    caveat: 'لا توجد أدلة عملية مستقلة بعد لـ Terraform أو تكامل Kubernetes.',
    nextAction: 'مجدولة بعد بوابة Gate R2 / الوحدة 4.',
  },
  6: {
    title: 'الوحدة 6: التحسين — الاستمرار في التطوير',
    evidenceSummary:
      'لم تبدأ في تقدم التعلم (أضاف P1-B مؤشرات SLI/SLO وميزانيات الأخطاء، تقارير ما بعد الحوادث بدون لوم، اختبارات أداء k6، Argo CD+Kyverno+Cosign، تدريبات DR، ومقدمة Go/MCP).',
    caveat: 'مجدولة بعد الوحدة 5.',
    nextAction: 'مجدولة بعد بوابة Gate R3 / الوحدة 5.',
  },
  7: {
    title: 'الوحدة 7: مشروع التخرج (Capstone)',
    evidenceSummary:
      'لم تبدأ في تقدم التعلم (أنهى P1-B مواصفات مشروع المنصة المستقل بـ 11 مخرجاً ومعيار نجاح/فشل بوابة Gate R5).',
    caveat: 'مستقل عن مراحل HiveBox 1–6؛ ويعمل كبوابة Gate R5 الإلزامية قبل تخصص بنية الذكاء الاصطناعي.',
    nextAction: 'البوابة النهائية المخططة للهندسة الأساسية.',
  },
};

export const MODULE_2_TOPIC_OVERRIDES_AR: Array<{ topic: string; evidenceOrGap: string }> = [
  {
    topic: '2.1 البرمجة — أساسيات Python (14/14 موضوعاً فرعياً)',
    evidenceOrGap:
      'تم تحديد 14/14 موضوعاً كـ «تمت الدراسة» في متتبع الوحدة 2؛ يحتاج تقييماً تكيفياً للقسم (≥90%) ومراجعة الإجابات قبل الترقية إلى «تمت المراجعة/مكتمل».',
  },
  {
    topic: '2.2 البرمجة — أدوات التطوير الشائعة (10/10 مواضيع فرعية)',
    evidenceOrGap:
      'تم التحقق من 10/10 مواضيع؛ تم إثبات استخدام VS Code وإضافة Python وأدوات التطوير في طلبات دمج HiveBox.',
  },
  {
    topic: '2.3 البرمجة — أساسيات Git (18/18 موضوعاً فرعياً)',
    evidenceOrGap:
      'تم التحقق من 18/18 موضوعاً؛ التفرع وسير عمل PR (#25، #27) وحل التعارضات وأساسيات rebase وحماية الفرع main موثقة.',
  },
  {
    topic: '2.4 نظام التشغيل — أساسيات Linux (13/13 موضوعاً فرعياً)',
    evidenceOrGap:
      'تم تحديد 13/13 موضوعاً كـ «تمت الدراسة» (أعمال التخزين RH124/RH134)؛ يحتاج تقييماً تكيفياً (≥90%) ومراجعة استذكار مستقلة.',
  },
  {
    topic: '2.5 نظام التشغيل — الأدوات والأوامر الشائعة (14/14 موضوعاً فرعياً)',
    evidenceOrGap:
      'تم تحديد 14/14 موضوعاً كـ «تمت الدراسة»؛ يحتاج تقييماً تكيفياً (≥90%) ومراجعة استذكار مستقلة لسطر الأوامر CLI.',
  },
  {
    topic: '2.6 نظام التشغيل — أساسيات برمجة Bash (15/15 موضوعاً فرعياً)',
    evidenceOrGap:
      'تم تحديد 15/15 موضوعاً كـ «تمت الدراسة»؛ يحتاج تقييماً تكيفياً (≥90%) ومراجعة عملية لسكربتات Shell.',
  },
  {
    topic: '2.7 الحاويات — أساسيات Docker (16/16 موضوعاً فرعياً)',
    evidenceOrGap:
      'تم تحديد 16/16 موضوعاً كـ «تمت الدراسة» + الاستخدام في HiveBox المرحلة 2؛ يحتاج تقييماً تكيفياً (≥90%) ومراجعة مستقلة للأساسيات.',
  },
  {
    topic: '2.8 الحاويات — أساسيات Docker CLI (11/11 موضوعاً فرعياً)',
    evidenceOrGap:
      'تم تحديد 11/11 موضوعاً كـ «تمت الدراسة» + تشغيل الحاوية في HiveBox المرحلة 2 (PR #6)؛ يحتاج تقييماً تكيفياً (≥90%) ومراجعة دورة حياة CLI.',
  },
  {
    topic: 'اختبار الوحدة 2 (الرسمي)',
    evidenceOrGap: 'الاختبار الرسمي للوحدة 2 مقيد بإغلاق التقييمات التكيفية للأقسام 2.1–2.8.',
  },
  {
    topic: 'أسئلة المقابلة للوحدة 2 (الرسمي)',
    evidenceOrGap: 'بوابة أسئلة المقابلة الرسمية المطلوبة جنباً إلى جنب مع الاختبار وHiveBox المرحلة 2.',
  },
  {
    topic: 'الدراسة النظرية لمكتبات Python للـ DevOps (os, json, subprocess, requests)',
    evidenceOrGap:
      'أُغلقت الدراسة النظرية بتاريخ 2026-12-12؛ والمختبر العملي المتكامل المنفصل أُكمل بتاريخ 2026-12-13 ويُتتبع بشكل مستقل.',
  },
  {
    topic: 'المختبر العملي المتكامل لمكتبات Python للـ DevOps (os, json, subprocess, requests)',
    evidenceOrGap:
      'مكتمل بتاريخ 2026-12-13: تكامل os/json/subprocess/requests، تشغيل سليم، HTTP 200، فحوصات Git/Docker، واجتياز 10/10 اختبارات وحدة. هذا المختبر لا يدعي إتقان venv/pip بشكل منفصل.',
  },
  {
    topic: '8 سيناريوهات تشخيص أعطال Linux والشبكات (RCA)',
    evidenceOrGap: 'سيناريوهات تشغيلية داعمة لتحليل السبب الجذري RCA على جهاز RHEL 9.8 الافتراضي.',
  },
  {
    topic: 'سكربت فحص الصحة بـ Bash على RHEL',
    evidenceOrGap:
      'ممارسة داعمة ضمن المسار ب SRE Dev فقط — وليست متطلباً رسمياً للوحدة 2 الأصلية أو HiveBox المرحلة 2.',
  },
  {
    topic: 'أساسيات API/REST/HTTP والنظافة الأمنية التشغيلية + أداة Python System Inspector',
    evidenceOrGap: 'جسر تشغيلي داعم في المسار ب يسبق مشروع Python System Inspector المصغر.',
  },
];

export const MODULE_2_CLOSURE_SEQUENCE_AR: string[] = [
  'نقطة تحقق مكتبات Python للـ DevOps النظرية [المسار ب] — مكتمل 2026-12-12.',
  'المختبر العملي المتكامل لمكتبات Python (os, json, subprocess, requests) [المسار ب] — مكتمل 2026-12-13؛ اجتياز 10/10 اختبارات.',
  'التحقق من عزل بيئات venv + pip وتثبيت الاعتماديات بشكل مستقل (غير مشمول في المختبر المتكامل 2026-12-13) [المسار ب].',
  'مراجعة أساسيات Python (2.1): أنواع البيانات، تدفق التحكم، الحلقات، الدوال، وإكمال التقييم التكيفي للقسم [المسار أ].',
  'إكمال مختبرات KodeKloud Shell Scripts العملية للمبتدئين [المسار أ].',
  'بناء والتحقق من سكربت فحص الصحة بـ Bash على جهاز RHEL (ممارسة SRE Dev مطلوبة، غير رسمية) [المسار ب].',
  'اجتياز فحص أدوات Linux الرسمية [المسار أ] + تشخيص 8 سيناريوهات أعطال Linux/الشبكات بشكل مستقل [المسار ب].',
  'اجتياز الفحص العملي لدورة حياة Docker CLI (create, run, stop, rm؛ مع استبعاد Compose) [المسار أ].',
  'بناء واختبار مشروع Python System Inspector المصغر (مهلة API آمنة، تحقق JSON، إعادة المحاولة، رموز الخروج) [المسار ب].',
  'اجتياز الاختبار الرسمي وأسئلة المقابلة للوحدة 2 [المسار أ].',
  'اجتياز محاكاة بوابة الأدلة Gate R0 (التنفيذ + الشرح + استكشاف الأعطال) قبل دخول الوحدة 3 [المسار أ + ب].',
];

export const HIVEBOX_PHASES_OVERRIDES_AR: Array<{
  phase: string;
  module: string;
  officialRequirement: string;
  recordedEvidence: string;
  caveat: string;
}> = [
  {
    phase: 'المرحلة 1: الانطلاق والإعداد',
    module: 'الوحدة 1',
    officialRequirement: 'تفريع مستودع HiveBox الرسمي على GitHub، لوحة Kanban، سير عمل PR فقط، التوثيق، و3 معرفات senseBox قريبة.',
    recordedEvidence: 'أُنجزت المهام الوظيفية للمرحلة 1 في yossefbelal1/Hivebox: README وTODO ولوحة Kanban وruleset لـ main وPRs #25/#27 و3 معرفات senseBox.',
    caveat: 'ملاحظة حوكمة منفصلة (تحتاج مراجعة): GitHub API يُبلغ fork: false (مستودع شخصي بدلاً من fork حرفي)، ويُتتبع بشكل مستقل عن الإتمام.',
  },
  {
    phase: 'المرحلة 2: الأساسيات — أداة CLI بالحاويات',
    module: 'الوحدة 2',
    officialRequirement: 'Git وVS Code وDocker، طابعة إصدار دلالي v0.0.1، ملف Dockerfile، وتوثيق اختبار البناء/التشغيل عبر PR.',
    recordedEvidence: 'ملف app.py يطبع HiveBox App Version: v0.0.1 ويخرج؛ Dockerfile (python:3.11-slim)؛ دمج PR #6؛ التحقق من البناء 8/8 وتشغيل الحاوية على RHEL 9.8.',
    caveat: 'مخرج CLI فقط — ليس نقطة نهاية REST API بعد. ولا يُغلق الوحدة 2 بمفرده.',
  },
  {
    phase: 'المرحلة 3: وضع الأساس (API وCI)',
    module: 'الوحدة 3',
    officialRequirement: 'تكامل openSenseMap، نقاط نهاية REST GET /version وGET /temperature، اختبارات وحدة، مدققات، CI، وOpenSSF Scorecard.',
    recordedEvidence: 'مجدولة حصراً بعد إغلاق الوحدة 2 + بوابة Gate R0.',
    caveat: 'يضيف المسار ب حداثة بيانات قابلة للتهيئة (استبدال افتراض الساعة الواحدة الصلب)، محاكاة مسارات الفشل، بوابات gitleaks + Trivy المنفصلة، وسجلات ADR #1–2.',
  },
  {
    phase: 'المرحلة 4: التوسع (Kind K8s والقياس Telemetry)',
    module: 'الوحدة 4',
    officialRequirement: 'Kind + Ingress-Nginx، نقطة /metrics لـ Prometheus، منطق الحالة، اختبارات تكامل، GHCR CD، وملفات K8s.',
    recordedEvidence: 'مجدولة بعد المرحلة 3.',
    caveat: 'يركز المسار ب على Kind + لوحة Grafana للقياس والحداثة، فحص Trivy config، 3 تدريبات حقن أعطال K8s، وقائمة الوعي بالتكلفة.',
  },
  {
    phase: 'المراحل 5–7: Valkey/S3 وGitOps/SRE ومشروع التخرج المستقل',
    module: 'الوحدات 5–7',
    officialRequirement: 'ذاكرة Valkey + تخزين S3 + /readyz + Helm/Kustomize + Terraform + Loki + GitOps/Argo CD + مستودع التخرج المستقل.',
    recordedEvidence: 'مراحل خارطة مستقبلية (تم تحديث توثيقها التفصيلي في P1-B).',
    caveat: 'قاعدة النطاق الرشيق ترفض تضخم Backstage/Go-Operator داخل HiveBox؛ وتبني الوحدة 7 مستودع تخرج منفصلاً.',
  },
];

export const HIVEBOX_SPECS_OVERRIDES_AR: Array<Partial<HiveBoxPhaseSpec>> = [
  {
    phase: 'المرحلة 1: الانطلاق وحوكمة المستودع',
    module: 'الوحدة 1',
    scopeStage: 'P0 Baseline',
    matchedSkills: ['تفرع Git وطلبات الدمج PRs', 'تخطيط Kanban', 'توثيق Markdown التقني'],
    functionalRequirements: [
      'تهيئة مستودع المشروع، README، خارطة TODO، لوحة Kanban، حماية فرع main عبر PRs، واختيار 3 معرفات senseBox متجاورة من openSenseMap.',
    ],
    acceptanceCriteria: [
      'حظر الدفع المباشر لفرع main عبر القواعد.',
      'ربط بطاقات Kanban بطلبات الدمج الموثقة.',
      'تسجيل قرار صريح لحالة fork: false مقابل هيكل المستودع الأصلي.',
    ],
    passAndFailureTests: {
      pass: 'دمج PR #25 وPR #27 بسلاسة مع تتبع اللوحة.',
      fail: 'رفض محاولة الدفع المباشر غير المراجع إلى main بواسطة قواعد الفرع.',
    },
    reviewableEvidence: ['yossefbelal1/Hivebox', 'لوحة Kanban #2', 'PR #25 & PR #27'],
    excludedTools: ['كود Python API', 'ملفات Dockerfile', 'فاحصات CI الأمنية'],
  },
  {
    phase: 'المرحلة 2: أداة CLI بالحاويات (v0.0.1)',
    module: 'الوحدة 2',
    scopeStage: 'P0 Baseline',
    matchedSkills: ['سكربت Python أساسي', 'Semantic Versioning', 'Dockerfile وDocker CLI'],
    functionalRequirements: [
      'تطبع أداة CLI بالحاويات عبارة HiveBox App Version: v0.0.1 وتخرج برمز 0.',
    ],
    acceptanceCriteria: [
      'اكتمال docker build بنظافة دون تلويث المضيف.',
      'تشغيل الحاوية يطبع سلسلة الإصدار المتوقعة ويخرج بسلاسة.',
    ],
    passAndFailureTests: {
      pass: 'أمر docker run --rm hivebox:v0.0.1 يطبع v0.0.1 (خروج 0) على RHEL 9.8.',
      fail: 'التحقق من التنظيف الآلي للحاوية (--rm) وفحص سلوك الخروج.',
    },
    reviewableEvidence: ['دمج PR #6', 'سجل بناء Docker 8/8 على RHEL 9.8'],
    excludedTools: ['FastAPI/Flask', 'Kubernetes', 'Valkey', 'أدوات أمن CI'],
  },
  {
    phase: 'المرحلة 3: REST API مصغر، حداثة قابلة للتهيئة، وبوابات أمن CI',
    module: 'الوحدة 3',
    scopeStage: 'P1-A Detailed',
    matchedSkills: ['طلبات Python HTTP ومعالجة الأخطاء', 'FastAPI REST JSON', 'محاكاة pytest', 'Ruff + Hadolint', 'gitleaks + Trivy (fs/image)', 'سجلات ADR خفيفة'],
    functionalRequirements: [
      'تقديم GET /version لإرجاع JSON لإصدار التطبيق المنشور.',
      'تقديم GET /temperature لجلب حساسات senseBox الثلاثة وحساب متوسط الحرارة المئوية وعرض بيانات الحداثة عبر حد قابل للتهيئة (FRESHNESS_MAX_AGE_SECONDS) بدلاً من فشل الساعة الواحدة الصلب.',
    ],
    acceptanceCriteria: [
      'عدم تعليق الـ API أبداً (تعيين مهل HTTP صريحة على الطلبات الخارجية).',
      'إصدار الحساسات القديمة لحالة freshness_status: "stale" مع العمر الفعلي بدلاً من تزييف بيانات سليمة.',
      'تشغيل بوابات منفصلة في GitHub Actions: Ruff+Hadolint، pytest، gitleaks، Trivy fs، بناء Docker، ثم Trivy image.',
    ],
    passAndFailureTests: {
      pass: 'استجابات 200 المحاكاة ضمن نافذة الحداثة تُرجع المتوسط الصحيح + حالة "fresh".',
      fail: 'محاكاة: (1) مهلة/500 من المزود -> 502/503 آمنة، (2) بيانات أقدم من الحد -> وسمها stale، (3) JSON تالف -> معالجة نظيفة، (4) تسريب تجريبي يصطاده gitleaks وثغرة CRITICAL يصطادها Trivy.',
    },
    reviewableEvidence: ['تشغيل GitHub Actions أخضر مع مخرجات SARIF/JSON', 'مخرجات pytest (نجاح + فشل)', 'ADR #1 (FastAPI والحداثة القابلة للتهيئة) + ADR #2 (gitleaks مقابل Trivy)'],
    excludedTools: ['Kubernetes / Kind', 'Valkey', 'MinIO', 'Prometheus/Grafana', 'Terraform'],
  },
  {
    phase: 'المرحلة 4: النشر على Kind Kubernetes ولوحة القياس MVP',
    module: 'الوحدة 4',
    scopeStage: 'P1-A Detailed',
    matchedSkills: ['شبكات السحابة/K8s', 'Kind + kubectl', 'Probes وحدود الموارد', 'Prometheus + Grafana', 'Trivy config', 'GHCR CD'],
    functionalRequirements: [
      'نشر HiveBox API على عنقود Kind محلي عبر Deployment وService وIngress-Nginx وفحوصات livenessProbe وreadinessProbe ومتغيرات بيئة قابلة للتهيئة.',
      'توفير /metrics لجمع Prometheus وإضافة مستويات الحرارة (<10 بارد جداً، 11–36 جيد، >37 حار جداً) + لوحة Grafana للقياس والحداثة.',
    ],
    acceptanceCriteria: [
      'الوصول للتطبيق عبر Ingress دون حيل NodePort.',
      'فرض طلبات وحدود CPU/Memory غير صفرية على الـ Pods.',
      'عرض معدل الطلبات والأخطاء (4xx/5xx) والكمون وحالة حداثة بيانات openSenseMap في Grafana.',
      'تقرير Trivy config خالٍ من ثغرات CRITICAL/HIGH؛ وCD يدفع صوراً بإصدارات إلى GHCR.',
    ],
    passAndFailureTests: {
      pass: 'نجاح GET /temperature و/metrics عبر Ingress وتعبئة لوحة Grafana.',
      fail: 'تنفيذ وتوثيق 3 حقون أعطال يدوية: (1) CrashLoopBackOff بأمر/متغير خاطئ، (2) كسر محدد Service مسبباً Ingress 503، (3) فشل readiness probe لإزالة نقاط النهاية بأمان.',
    },
    reviewableEvidence: ['ملفات Kind وK8s + سجل فحص Trivy config', 'لقطة شاشة Grafana للقياس', '3 تقارير RCA لأعطال K8s + ADR #3 + قائمة الوعي بالتكلفة'],
    excludedTools: ['Valkey', 'MinIO', 'Argo CD', 'Kyverno', 'عنقود Terraform سحابي'],
  },
  {
    phase: 'المرحلة 5: أتمتة البنية IaC، التخزين/الكاش ذو الحالة، والسجلات المهيكلة',
    module: 'الوحدة 5',
    scopeStage: 'P1-B Completed',
    matchedSkills: ['Terraform Remote State + Plan-in-PR', 'ميزانية AWS وهدم آمن', 'Helm + Kustomize', 'نظافة الأسرار', 'Valkey + تخزين S3', 'Grafana Alloy + Loki (trace_id)'],
    functionalRequirements: [
      'توفير VPC سحابي وأدوار IAM بأقل صلاحية وحالة S3 بعيدة عبر Terraform معياري وفحوصات plan في PR.',
      'دمج كاش Valkey + مخزن متوافق مع S3 في HiveBox API مع فحص GET /readyz المعتمد على التبعيات (503 إذا تعذر الوصول أو تقادم >دورتين) + ربط trace_id عبر سجلات JSON.',
    ],
    acceptanceCriteria: [
      'صفر أسرار نصية مكشوفة في Git أو قيم Helm أو طبقات الحاويات.',
      'سجلات JSON مهيكلة تتضمن trace_id والمسار وstatus_code وكمون التبعيات وتُجمع في Grafana Loki.',
      'تنفيذ Terraform apply ثم destroy نظيف مع تفعيل تنبيه ميزانية AWS.',
    ],
    passAndFailureTests: {
      pass: 'GET /readyz يُرجع 200 OK عند استجابة Valkey وS3 و>=50%+1 من الحساسات.',
      fail: 'إيقاف Valkey أو كسر صلاحيات S3 -> التحقق من إرجاع /readyz فوراً لـ 503 مع بقاء /healthz منفصلاً، وعزل العطل عبر trace_id في Loki، والهدم النظيف دون رسوم يتيمة.',
    },
    reviewableEvidence: ['سجلات Terraform Plan/Apply/Destroy + تنبيه الميزانية', 'تراكبات Helm + Kustomize', 'لقطة استعلام trace_id في Loki', 'ADR #4 وADR #5'],
    excludedTools: ['ازدواجية Pulumi + OpenTofu', 'شبكة خدمات متعددة العناقيد', 'مشغلات Go مخصصة'],
  },
  {
    phase: 'المرحلة 6: تسليم GitOps، حواجز السياسات، SLOs وتدريب التعافي من الكوارث',
    module: 'الوحدة 6',
    scopeStage: 'P1-B Completed',
    matchedSkills: ['Argo CD Pull GitOps', 'سياسات Kyverno', 'NetworkPolicy العزل المرن', 'Cosign + SBOM', 'SLIs/SLOs + اختبار حمل k6', 'النسخ الاحتياطي/الاستعادة DR + تقرير ما بعد الحادث'],
    functionalRequirements: [
      'الانتقال إلى Argo CD Pull GitOps لإدارة بيئات staging/prod عبر Kustomize تصريحياً.',
      'فرض ضوابط سلسلة التوريد (توقيع Cosign + SBOM + Dependabot)، 2–3 سياسات Kyverno، سياسة NetworkPolicy بالرفض الافتراضي، مؤشرات SLI/SLO وتنبيهات الاحتراق، اختبار حمل k6، وتدريب استعادة احتياطي موقوت.',
    ],
    acceptanceCriteria: [
      'يعكس Argo CD الانحراف اليدوي لـ kubectl تلقائياً أو يرصد حالة OutOfSync بوضوح.',
      'يرفض Kyverno الـ Pods ذات الصلاحيات المرتفعة أو root عند القبول؛ ويحظر NetworkPolicy الخروج غير المصرح به.',
      'توثيق تقرير ما بعد الحادث بدون لوم (Blameless Postmortem) بعد انقطاع محقون وقياس RTO وRPO الفعليين.',
    ],
    passAndFailureTests: {
      pass: 'مزامنة Argo CD خضراء + خط أساس k6 يحقق كمون p95 واتفاقية توفر 99.x%.',
      fail: '(1) تطبيق Pod root غير متوافق -> يرفضه Kyverno؛ (2) تعديل Deployment يدوياً -> يكتشفه Argo CD؛ (3) إتلاف/مسح الحالة -> استعادتها ضمن RTO/RPO المقاس وكتابة Postmortem.',
    },
    reviewableEvidence: ['سجلات إنفاذ Argo CD وKyverno', 'تحقق Cosign + مخرج SBOM', 'لوحة SLO + تقرير k6', 'تدريب DR الموقوت + Blameless Postmortem'],
    excludedTools: ['بوابة Backstage كاملة داخل HiveBox', 'مشغل Go Kubernetes مخصص', 'تقديم GPU/LLM داخل HiveBox'],
  },
  {
    phase: 'المرحلة 7: الانتقال لمشروع التخرج (قاعدة المستودع المستقل)',
    module: 'الوحدة 7',
    scopeStage: 'P1-B Completed',
    matchedSkills: ['معمارية منصات شاملة', '3–5 سجلات ADR ونموذج تهديد', 'تكامل GitOps + SRE + الأمن + FinOps'],
    functionalRequirements: [
      'تنفيذ الوحدة 7 خارج HiveBox في مستودع مستقل مخصص لإثبات المعمارية المستقلة وقابلية النقل عبر جميع مخرجات التخرج الـ 11.',
    ],
    acceptanceCriteria: [
      'التحقق الشامل من المخرجات الـ 11 (المعمارية، ADRs، Terraform، K8s، CI+Argo CD، سلسلة التوريد، SLOs، حقن الأعطال، النسخ الاحتياطي/DR، k6+FinOps، العرض التقديمي).',
    ],
    passAndFailureTests: {
      pass: 'إعادة بناء مستقلة نظيفة من الصفر حتى SLOs مرصودة عبر IaC + GitOps.',
      fail: 'اجتياز محاكاة حقن الأعطال، تدقيق أمان Kyverno، والتعافي عبر كتيبات التشغيل Runbooks المكتوبة ذاتياً.',
    },
    reviewableEvidence: ['مستودع التخرج المستقل للوحدة 7', 'اجتياز معيار Gate R5 ← فتح مسار بنية الذكاء الاصطناعي'],
    excludedTools: ['أي اعتماد على كود HiveBox (يجب أن يكون مستقلاً تماماً)'],
  },
];

export const EVIDENCE_GATES_CAREER_AR: EvidenceGateItem[] = [
  {
    gateId: 'Gate R0',
    title: 'العمليات الأساسية ونظافة CLI والسكربتات',
    targetRoles: ['مسؤول Linux مبتدئ', 'متدرب عمليات سحابية', 'متدرب IT / DevOps'],
    applicationWindow: 'إعداد السيرة الذاتية ATS CV v0.5 ومحفظة GitHub',
    executeCheck: 'كتابة سكربتات Bash وPython تشغيلية آمنة باستخدام venv ومتغيرات البيئة وقوائم subprocess ومهل HTTP الصريحة ورموز الخروج + إدارة دورة حياة Docker CLI.',
    explainCheck: 'تتبع مسار فشل Client -> DNS -> TCP/TLS -> HTTP -> JSON وشرح صلاحيات Linux ونقاط تحميل LVM دون حفظ الأعلام عن ظهر قلب.',
    troubleshootCheck: 'تشخيص وإصلاح جميع سيناريوهات RCA الثمانية لـ Linux والشبكات بشكل مستقل (systemd، ارتفاع CPU/RAM، امتلاء القرص/inodes 100%، فشل DNS، المنافذ ss/جدار الحماية، تعذر الوصول لـ DB، رفض الصلاحيات، رموز خروج Bash).',
    requiredArtifacts: ['مستودع Python System Inspector مع اختبارات الأخطاء', 'HiveBox المرحلة 2 CLI v0.0.1', '8 تقارير تشخيص RCA موثقة', 'سيرة ذاتية ATS CV v0.5'],
  },
  {
    gateId: 'Gate R1',
    title: 'تسليم البرمجيات وموثوقية الـ API وبوابات أمن CI',
    targetRoles: ['مهندس DevOps مبتدئ', 'مهندس دعم البناء والإصدار'],
    applicationWindow: 'بدء التقديم الأسبوعي المستهدف (مصر / الشرق الأوسط / عمل عن بُعد مختار)',
    executeCheck: 'بناء خدمة FastAPI متعددة المراحل غير جذرية (non-root)، اختبار مسارات الفشل بالمحاكاة، وتشغيل GitHub Actions مع Ruff وHadolint وgitleaks وTrivy fs/image.',
    explainCheck: 'التمييز بين gitleaks (أسرار Git) وTrivy (الثغرات CVEs) والمدققات؛ وتبرير قرارات ADR ومنطق حداثة الحساسات القابل للتهيئة.',
    troubleshootCheck: 'كسر وإصلاح متعمد لـ: (أ) معالجة 503/المهلة في pytest، (ب) حظر تسريب سري عبر gitleaks، و(ج) فشل صورة لوجود ثغرة CRITICAL عبر Trivy.',
    requiredArtifacts: ['مستودع HiveBox المرحلة 3 مع مخرجات CI خضراء', 'سجلا ADR #1 وADR #2', 'سيرة ذاتية ATS CV v1.0', 'متتبع الوظائف + تدقيق 20 إعلان وظيفي محلي'],
  },
  {
    gateId: 'Gate R2',
    title: 'شبكات السحابة وعمليات Kubernetes والقياس Telemetry',
    targetRoles: ['مهندس DevOps مبتدئ / مشارك', 'مهندس دعم سحابي', 'مهندس عمليات سحابية'],
    applicationWindow: 'ذروة التقديم لمقابلات المبتدئين وبداية المسار المهني (هدف 2027 الأساسي)',
    executeCheck: 'نشر الـ API بالحاويات على Kind مع Ingress وProbes وحدود الموارد وGHCR CD وفحص Trivy config ولوحة Prometheus/Grafana حية.',
    explainCheck: 'تتبع حركة الدخول من المتصفح إلى نقاط نهاية Pod؛ وشرح شبكات VPC/CIDR/SG مقابل NACL وإشارات القياس الذهبية Golden Signals.',
    troubleshootCheck: 'حقن وعزل وإصلاح 3 أعطال K8s حقيقية عبر kubectl logs/describe/events (CrashLoopBackOff، كسر توجيه Service/Ingress، ومهلة OOM/probe).',
    requiredArtifacts: ['HiveBox المرحلة 4 Kind + واجهة قياس Grafana', '3 تقارير RCA لأعطال K8s', 'قائمة المختبرات الواعية بالتكلفة', 'سجل سد فجوات المقابلات'],
  },
  {
    gateId: 'Gate R3',
    title: 'أتمتة البنية السحابية والتبعيات ذات الحالة',
    targetRoles: ['مهندس DevOps', 'مهندس بنية تحتية سحابية'],
    applicationWindow: 'ترقية الأدوار المستهدفة إلى البنية التحتية السحابية ومهندسي DevOps المتوسطين',
    executeCheck: 'توفير وهدم شبكة AWS VPC/IAM/S3 بأمان عبر Terraform Remote State + Plan-in-PR؛ وتشغيل Valkey + S3 + Helm/Kustomize دون أسرار نصية.',
    explainCheck: 'شرح قفل وانحراف حالة Terraform، مبدأ أقل صلاحية في IAM، تنبيهات الميزانية، حدود حقن الأسرار، والفرق بين /readyz و/healthz.',
    troubleshootCheck: 'تتبع انقطاع تبعية متسلسل عبر API -> Valkey -> المصدر الخارجي باستخدام سجلات Loki المهيكلة وربط trace_id.',
    requiredArtifacts: ['HiveBox المرحلة 5 + إثبات تكلفة Terraform Plan/Destroy', 'التحقق من نظافة الأسرار', 'سيرة ذاتية ATS CV v2.0'],
  },
  {
    gateId: 'Gate R4',
    title: 'حواجز هندسة المنصات وعمليات SRE',
    targetRoles: ['مهندس منصات مشارك', 'مهندس DevOps بنهج SRE'],
    applicationWindow: 'دخول مسار هندسة المنصات ومجمعات العمل عن بُعد العالمية وEMEA',
    executeCheck: 'إدارة النشر التصريحي عبر Argo CD GitOps؛ وفرض سياسات قبول Kyverno وNetworkPolicies وتوقيع Cosign ومؤشرات SLI/SLO وخط أساس k6.',
    explainCheck: 'شرح Pull GitOps مقابل Push CI، قواعد تجميد ميزانية الأخطاء، العزل المرن Multi-Tenancy، تحسين تكلفة Kubernetes FinOps، وحدود MCP للقراءة فقط.',
    troubleshootCheck: 'تنفيذ تدريب حقيقي للنسخ الاحتياطي والاستعادة DR بقياس RTO/RPO الفعلي، عكس الانحراف اليدوي عبر GitOps، وكتابة تقرير Blameless Postmortem.',
    requiredArtifacts: ['HiveBox المرحلة 6 Argo CD + Kyverno + تقرير ما بعد الحادث', 'سجل تحقق استعادة DR', 'ورقة تحسين FinOps'],
  },
  {
    gateId: 'Gate R5',
    title: 'اكتمال المنصة الأساسية (الدفاع عن التخرج وفتح مسار بنية AI)',
    targetRoles: ['مهندس منصات (Platform)', 'مهندس بنية تحتية ← الترقية إلى مهندس منصات أول / منصات AI'],
    applicationWindow: 'اكتمال محفظة مهندس المنصات؛ فتح مراحل بنية الذكاء الاصطناعي الاختيارية A–D بعد الوحدة 7',
    executeCheck: 'تسليم مستودع مستقل خارج HiveBox يجمع Terraform + بوابات أمن CI + GitOps + السياسات ككود + القياس/SLO + DR + FinOps.',
    explainCheck: 'الدفاع عن المقايضات المعمارية عبر 3–5 سجلات ADR ونموذج التهديد ونطاقات الفشل ومحركات التكلفة السحابية الشهرية.',
    troubleshootCheck: 'اجتياز اختبار قبول أمني محاكى + استعادة تدهور خدمة حي باتباع كتيبات التشغيل Runbooks الموثقة ذاتياً.',
    requiredArtifacts: ['مستودع مشروع التخرج المستقل للوحدة 7', '3–5 ADRs + نموذج التهديد + ورقة FinOps', 'سيرة ذاتية ATS CV v3.0', 'الفتح الرسمي لمسار البنية التحتية للذكاء الاصطناعي'],
  },
];

export const EFFORT_HOURS_BREAKDOWN_AR: EffortBreakdownItem[] = [
  { module: 'المتبقي من M1 (المسار أ+ب)', studyHours: '1-2 س', labsHours: '1-2 س', projectHours: '1-2 س', debugQuizHours: '1 س', reviewAdrHours: '2-3 س', totalBand: '6-10 ساعات' },
  { module: 'المتبقي من M2 (المسار أ+ب)', studyHours: '10-14 س', labsHours: '14-22 س', projectHours: '10-15 س', debugQuizHours: '4-6 س', reviewAdrHours: '6-8 س', totalBand: '44-65 ساعة' },
  { module: 'M3 (+ HiveBox المرحلة 3)', studyHours: '8-12 س', labsHours: '12-16 س', projectHours: '12-18 س', debugQuizHours: '5-8 س', reviewAdrHours: '5-8 س', totalBand: '42-62 ساعة' },
  { module: 'M4 (+ HiveBox المرحلة 4)', studyHours: '14-20 س', labsHours: '20-28 س', projectHours: '16-24 س', debugQuizHours: '8-12 س', reviewAdrHours: '7-10 س', totalBand: '65-94 ساعة' },
  { module: 'M5 (+ HiveBox المرحلة 5)', studyHours: '14-20 س', labsHours: '24-34 س', projectHours: '20-30 س', debugQuizHours: '8-12 س', reviewAdrHours: '8-12 س', totalBand: '74-108 ساعات' },
  { module: 'M6 (+ HiveBox المرحلة 6)', studyHours: '14-20 س', labsHours: '22-30 س', projectHours: '18-26 س', debugQuizHours: '8-12 س', reviewAdrHours: '7-10 س', totalBand: '69-98 ساعة' },
  { module: 'M7 (مشروع التخرج المستقل)', studyHours: '6-10 س', labsHours: '12-16 س', projectHours: '24-38 س', debugQuizHours: '8-12 س', reviewAdrHours: '8-12 س', totalBand: '58-88 ساعة' },
];

export const SKILL_DISTRIBUTION_CATALOG_AR: SkillDistributionItem[] = [
  {
    skill: 'عدم يقين الذكاء الاصطناعي، نظافة الأوامر وبوابات الموافقة البشرية',
    domain: 'AI-Era',
    stage: 'M1-M2',
    track: 'Track B: SRE Dev Extension',
    depth: 'Understand',
    rationale: 'يمنع النسخ واللصق الأعمى لأوامر Shell الخطيرة أو تسريب الاعتماديات منذ اليوم الأول.',
  },
  {
    skill: 'تشخيص أعطال Linux والشبكات التشغيلية RCA (8 سيناريوهات أساسية)',
    domain: 'SRE',
    stage: 'M1-M2',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: 'أكدت 100% من وظائف Cloud Ops و88.9% من وظائف المبتدئين في عينة 2026-12-12 على الحوادث واستكشاف الأعطال.',
  },
  {
    skill: 'عقود API (OpenAPI، AuthN/AuthZ، Idempotency، حد المعدل 429) وأساسيات SQL/NoSQL',
    domain: 'Platform',
    stage: 'M3-M4',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: 'وُضعت في M3 مع FastAPI بدلاً من إثقال M2؛ وتُرسّخ أمان الـ API والتخزين دون توسع مبكر في إدارة قواعد البيانات.',
  },
  {
    skill: 'توجيه Nginx HTTP ← تصميم الأنظمة قبل السحابة والتوفير اليدوي لـ AWS',
    domain: 'Platform',
    stage: 'M3-M4',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: 'يفرض فهم توجيه HTTP قبل موازنات الأحمال، وتصميم الأنظمة والطوابير غير المتزامنة قبل السحابة، والتوفير اليدوي قبل Terraform.',
  },
  {
    skill: 'بوابات أمن CI (gitleaks + Trivy) + التخزين المؤقت للـ CI وسجلات ADR',
    domain: 'Platform',
    stage: 'M3-M4',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: 'تمنع البوابات الحتمية السريعة والآمنة للتخزين المؤقت تضخم خطوط CI مع فرض نظافة سلسلة التوريد مبكراً.',
  },
  {
    skill: 'وكلاء كتابة الكود والاختبارات بالذكاء الاصطناعي (فوق بوابة CI)',
    domain: 'AI-Era',
    stage: 'M3-M4',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    rationale: 'مفيدة فقط بعد إتقان Python يدوياً في M2؛ وتتحقق أدوات Ruff + pytest + gitleaks من كل تعديل مقترح.',
  },
  {
    skill: 'Prometheus وGrafana والإشارات الذهبية ومؤشرات SLI الأولية',
    domain: 'SRE',
    stage: 'M3-M4',
    track: 'Track A: Original Roadmap',
    depth: 'Hands-on',
    rationale: 'ينقل القراءة النظرية للركائز الثلاث إلى قياس حي فعلي داخل HiveBox المرحلة 4.',
  },
  {
    skill: 'Gateway API ومحاكيات السحابة المحلية (Floci)',
    domain: 'Platform',
    stage: 'M3-M4',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    rationale: 'معرفة مسار الترقية والبدائل دون تعقيد مخرجات M4 المعتمدة على Kind + Ingress-Nginx.',
  },
  {
    skill: 'وحدات Terraform + الحالة البعيدة + نظافة الأسرار + Helm/Kustomize',
    domain: 'Platform',
    stage: 'M5-M6',
    track: 'Track A: Original Roadmap',
    depth: 'Hands-on',
    rationale: 'التركيز على أداة IaC واحدة (Terraform) وحزمة تهيئة (Helm/Kustomize) يحقق أعلى قابلية توظيف في 2027.',
  },
  {
    skill: 'تشفير KMS، الأنظمة الموزعة (CAP/النسخ/التقسيم) ومفاهيم OpenTelemetry',
    domain: 'SRE',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Understand',
    rationale: 'يشفر حالة Terraform/S3 عبر KMS، ويضيف مفاهيم الأنظمة الموزعة قبل K8s ذي الحالة، ويربط trace_id في Loki بمقاطع OTel.',
  },
  {
    skill: 'Ansible مقابل Terraform، تعدد السحب (AWS/GCP/Azure) ومقايضات Serverless',
    domain: 'Platform',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Understand',
    rationale: 'يدرّس Serverless حصراً بعد الحوسبة/الشبكات/التخزين ويوضح الفرق بين تهيئة النظام وتوفير البنية دون تكرار مختبرات 3 سحب.',
  },
  {
    skill: 'OpenTofu وPulumi وشبكة خدمات Istio (mTLS / تقسيم الحركة)',
    domain: 'Platform',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    rationale: 'وضوح مفاهيمي بعد Ingress/Gateway API دون تعطيل التقدم الأساسي بسبب تكرار أدوات IaC أو شبكات الخدمة.',
  },
  {
    skill: 'Argo CD GitOps + حواجز Kyverno Policy-as-Code + العزل متعدد المستأجرين',
    domain: 'Platform',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: 'يحول أساسيات DevOps إلى حواجز منصة حقيقية (RBAC وNetworkPolicy وKyverno ومنع التشغيل كـ root).',
  },
  {
    skill: 'حسابات SLIs/SLOs/ميزانية الأخطاء، دورة الحوادث، تقارير ما بعد الحادث وتدريبات DR',
    domain: 'SRE',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Hands-on',
    rationale: 'يسد غياب SRE في M6 الأصلية بقواعد تجميد ميزانية الأخطاء الصريحة والتحقق الزمني من الاستعادة.',
  },
  {
    skill: 'OpenCost / Karpenter / Crossplane / بوابات Backstage IDP / Argo Rollouts',
    domain: 'Platform',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    rationale: 'صفر تضخم مختبرات إلزامي أثناء الأساسيات؛ يُختار طوعاً في مشروع التخرج أو توسع مهندس المنصات المبكر.',
  },
  {
    skill: 'مفاهيم AIOps/MCP المعتمدة على المراقبة، وCI-First MLOps وLLM-First RAG',
    domain: 'AI-Era',
    stage: 'M5-M6',
    track: 'Track B: SRE Dev Extension',
    depth: 'Awareness',
    rationale: 'مؤجل حتى تتوافر السجلات والقياسات والتتبع وSLOs وCI؛ أساسيات مفاهيمية فقط داخل الأساسيات مع بقاء البناء الكامل بعد M7.',
  },
  {
    skill: 'مشروع التخرج المستقل للمنصة (Golden Path + ADRs كاملة + SLO + DR)',
    domain: 'Platform',
    stage: 'M7 Capstone',
    track: 'Track A: Original Roadmap',
    depth: 'Hands-on',
    rationale: 'بوابة Gate R5 الإلزامية لإغلاق الهندسة الأساسية قبل أي تخصص في بنية الذكاء الاصطناعي.',
  },
  {
    skill: 'تقديم vLLM / Triton، مشغل NVIDIA GPU Operator، MIG، وDCGM Exporter',
    domain: 'AI Infra',
    stage: 'Post-M7 AI Infra',
    track: 'Post-Core Specialization',
    depth: 'Deferred',
    rationale: 'يتطلب إتقان Linux وجدولة K8s والشبكات وIaC وPrometheus أولاً (بعد Gate R5 فقط).',
  },
  {
    skill: 'شبكات الذكاء الاصطناعي الموزعة (RDMA وRoCEv2 وInfiniBand) وبوابات AI / FinOps التوكنات',
    domain: 'AI Infra',
    stage: 'Post-M7 AI Infra',
    track: 'Post-Core Specialization',
    depth: 'Deferred',
    rationale: 'تخصص مستوى Staff/Architect مبني على التكلفة لكل مليون توكن وتوجيه حساسية البيانات (المراحل C–D).',
  },
];

export const ENGINEERING_DEPTH_SCALE_AR: EngineeringDepthScaleItem[] = [
  {
    code: 'L1',
    label: 'L1 إلمام (Awareness)',
    definition: 'فهم ماهية التقنية أو المشكلة، وسبب وجودها، ومتى لا ينبغي اعتمادها.',
    proofBar: 'شرح مفاهيمي موجز للمقايضات دون ادعاء مهارة تنفيذ.',
    antiConfusionRule: 'ذكر Backstage أو eBPF في وصف وظيفي لا يتطلب أبداً بناء أحدهما خلال M2–M5.',
  },
  {
    code: 'L2',
    label: 'L2 معرفة عملية (Working)',
    definition: 'استخدام الخيارات الموثقة والتهيئات والقوالب الموجودة بأمان ضمن مهام موجهة.',
    proofBar: 'تنفيذ صحيح لسطر الأوامر/التهيئة مع شرح الآثار الجانبية وإشارات الفشل.',
    antiConfusionRule: 'نسخ قوالب Helm أو مقتطفات Terraform لا يُثبت الكفاءة التشغيلية.',
  },
  {
    code: 'L3',
    label: 'L3 تطبيق عملي مستقل (Hands-on)',
    definition: 'بناء وتهيئة وأتمتة واختبار المكونات بشكل مستقل من الصفر.',
    proofBar: 'طلب دمج/مستودع قابل لإعادة الإنتاج مع اختبارات آلية لمسارات النجاح والفشل (`pytest`, `Trivy`, `Plan`).',
    antiConfusionRule: 'يجب أن يعمل بشكل متكرر وقابل لإعادة الإنتاج خارج حيل الجهاز الشخصي.',
  },
  {
    code: 'L4',
    label: 'L4 كفاءة تشغيلية (Operational)',
    definition: 'تشغيل ومراقبة القياسات وحقن الأعطال واستكشاف الجذور تحت ظروف فشل واقعية.',
    proofBar: 'إعادة إنتاج العطل ← عزل السبب الجذري من السجلات/القياسات/الأحداث ← التحقق من الإصلاح + تقرير RCA.',
    antiConfusionRule: 'الحد الأدنى للجاهزية الوظيفية (`Gate R0–R2`) عبر Linux والشبكات والـ APIs وK8s.',
  },
  {
    code: 'L5',
    label: 'L5 متقدم (Advanced)',
    definition: 'تحسين الكمون/التكلفة/الإنتاجية، تحصين أمان سلسلة التوريد، وتوسيع منصات متعددة الأحمال.',
    proofBar: 'مقارنات قبل/بعد كمية للكمون/التكلفة + مخرجات موقعة + تدريبات السياسات والتعافي DR.',
    antiConfusionRule: 'المستوى المستهدف لإغلاق الأساسيات (`M6–M7`) والدخول لأدوار Platform / SRE الأعلى.',
  },
  {
    code: 'L6',
    label: 'L6 معمارية الأنظمة (Architecture)',
    definition: 'تصميم بنية تحتية متعددة الأنظمة تحت قيود الموثوقية والأمن والميزانية وتبرير المقايضات.',
    proofBar: 'سجلات ADR/RFC مكتوبة، نماذج تهديد، عزل نطاق الانفجار، ونماذج اقتصاديات الوحدة.',
    antiConfusionRule: 'معيار نخبة Staff / Principal / مهندس معمارية بنية الذكاء الاصطناعي.',
  },
];

export const TOP_TIER_COMPETENCY_MAP_AR: TopTierCompetencyItem[] = [
  {
    id: 1,
    area: '1. أساسيات نواة Linux وهندسة الأنظمة',
    placementTag: 'Learn Now',
    whyItMatters: 'كل حاوية وعقدة Kubernetes ومضيف GPU يعمل على Linux؛ وأكثر من 90% من الأعطال الحقيقية تظهر كأعطال نظام أو قرص أو عمليات أو إشارات أو cgroups.',
    whenToLearn: 'تشغيلي L4 في M2 ← تعمق cgroups/perf/eBPF في M6 ومستوى L5 بعد M7.',
    prerequisites: 'سطر الأوامر وإدارة RHEL (`M2` 2.4–2.6).',
    expectedDepth: 'L4 تشغيلي (M2–M6) ← L5–L6 متقدم (بعد M7).',
    practicalEvidence: 'حل 8 تدريبات RCA لنظام التشغيل/الشبكة + ملاحظة تشخيص تشبع k6/perf وتقييد cgroup.',
    careerRelevance: 'أساسي من أدوار Linux/Cloud Ops للمبتدئين حتى ضبط النواة في مستوى Staff AI.',
  },
  {
    id: 2,
    area: '2. الشبكات والأنظمة الموزعة',
    placementTag: 'Learn Now',
    whyItMatters: 'يربط سطر أوامر النظام بشبكات VPC السحابية وIngress/DNS في K8s وأعطال TLS وإعادة المحاولة والضغط الخلفي والتحول بين المناطق.',
    whenToLearn: 'HTTP/DNS في M2 ← جسر شبكات السحابة/K8s في M4 ← أنماط فشل التوزيع في M5–M7 ← RDMA بعد M7.',
    prerequisites: 'مقابس Linux (`ss/dig`) وأساسيات HTTP/REST.',
    expectedDepth: 'L4 تشغيلي (`M2–M4`) ← L5–L6 موزع متعدد المناطق (`M6–Post-M7`).',
    practicalEvidence: 'تتبع حزمة Client->DNS->TLS->Ingress->Service->Pod + محاكاة تعطل/تعافي اعتمادية Valkey.',
    careerRelevance: 'أكبر عائق يفصل مهندسي SRE/Platform الحقيقيين عن ناسخي السكربتات (75% في إعلانات SRE).',
  },
  {
    id: 3,
    area: '3. السحابة ومعمارية البنية التحتية',
    placementTag: 'Learn Now',
    whyItMatters: 'يوحّد توفير VPC وIAM والحالة البعيدة والترقية عبر البيئات وعزل نطاق التأثير بشكل قابل لإعادة الإنتاج.',
    whenToLearn: 'قائمة التكلفة M4 ← شبكات AWS VPC وIAM بـ Terraform في M5 ← البيئات المتعددة والتخرج M6–M7.',
    prerequisites: 'جسر الشبكات (`M4`) + بوابات Git/CI (`M3`).',
    expectedDepth: 'L4–L5 متقدم (`M5–M7`) ← L6 مناطق الهبوط والخدمة الذاتية (`Post-M7`).',
    practicalEvidence: 'Terraform معياري مع Plan-in-PR + حالة AWS S3 بعيدة + إثبات هدم واعٍ بالتكلفة + ADRs #4–#5.',
    careerRelevance: 'إشارة توظيف محورية في 76%–84% من إعلانات Platform وDevOps.',
  },
  {
    id: 4,
    area: '4. Kubernetes المتقدم وهندسة المنصات',
    placementTag: 'Introduce Conceptually',
    whyItMatters: 'يرتقي بنشر التطبيقات الفردية إلى مسارات ذهبية محكومة متعددة المستأجرين دون الغرق في تضخم Backstage/Crossplane المبكر.',
    whenToLearn: 'أساسيات Kind/Probes/Ingress في M4 ← Helm/Kustomize في M5 ← Argo CD/Kyverno في M6 ← IDP/Crossplane بعد M7.',
    prerequisites: 'Docker (`M3`)، شبكات السحابة (`M4`)، Terraform (`M5`).',
    expectedDepth: 'L4 تشغيلي (`M4–M5`) ← L5 حواجز المنصة (`M6–M7`) ← L6 بوابات ومشغلات (`Post-M7`).',
    practicalEvidence: '3 تقارير RCA لأعطال Kind (`M4`) + استعادة انحراف Argo CD ورفض Kyverno (`M6`) + مستودع M7.',
    careerRelevance: 'تُظهر إعلانات Staff+ نسبة 70.3% لـ K8s و23.4% لـ IDP/Crossplane مقابل ~2% للمبتدئين.',
  },
  {
    id: 5,
    area: '5. SRE والمراقبة وSLOs وإدارة الحوادث',
    placementTag: 'Learn Now',
    whyItMatters: 'أعلى كفاءة SRE رقم 1 (94.2% في العينة)؛ تحوّل التنبيهات التفاعلية إلى ميزانيات أخطاء قابلة للقياس وتشخيص سريع وتعافٍ مثبت.',
    whenToLearn: 'الإشارات الذهبية M4 ← Loki+trace_id M5 ← SLIs/SLOs/Error Budgets/DR/Postmortems M6 ← عمق OTel بعد M7.',
    prerequisites: 'نقاط نهاية API (`M3`)، خدمة بالحاويات (`M4`).',
    expectedDepth: 'L4 (`M4–M5`) ← L5 عمليات SRE (`M6–M7`) ← L6 تتبع OTel الموزع (`Post-M7`).',
    practicalEvidence: 'لوحة Grafana حية للحداثة والكمون + تدريب استعادة DR موقوت + Blameless Postmortem.',
    careerRelevance: 'يميز مهندسي SRE المرنين عن فرق إطفاء الحرائق التشغيلية.',
  },
  {
    id: 6,
    area: '6. هندسة الأمن وأمن سلسلة التوريد',
    placementTag: 'Learn Now',
    whyItMatters: 'أعلى إشارة عبر الأسواق (84%–90% DevOps/Platform؛ 57.8% Staff+)؛ يؤمّن الأسرار والصور وIaC وطلبات الدمج المدعومة بالذكاء الاصطناعي حتمياً.',
    whenToLearn: 'نظافة الأسرار والصلاحيات M2 ← gitleaks + Trivy M3–M4 ← Cosign + SBOM + Kyverno + Threat Model M6–M7.',
    prerequisites: 'نظافة Git (`M2`)، خطوط CI (`M3`).',
    expectedDepth: 'L4 تشغيلي (`M3–M4`) ← L5 سلسلة التوريد (`M6–M7`) ← L6 ثقة صفرية (`Post-M7`).',
    practicalEvidence: 'اصطياد تسريب متعمد بـ gitleaks، وثغرة CRITICAL بـ Trivy، وحظر Pod ذي صلاحيات بـ Kyverno، وتوقيع OCI.',
    careerRelevance: 'بوابة إلزامية في فرق المؤسسات بالقاهرة والخليج وEMEA والمنصات العالمية.',
  },
  {
    id: 7,
    area: '7. Python وGo لهندسة البنية التحتية',
    placementTag: 'Learn After Core',
    whyItMatters: 'تشغّل Python (56%–70%) الأتمتة ولوحات تحكم AI؛ وتبني Go (51.6% Staff+ / 50% SRE) مشغلات K8s الحقيقية وأدوات CLI ومصدّرات القياس.',
    whenToLearn: 'Python `L3–L4` في M2–M3؛ وتُقدّم Go **مفاهيمياً في M6** وتُبنى **عملياً بعد M7** حتى لا تعيق سرعة الوظيفة الأولى.',
    prerequisites: 'مكتبات/APIs بـ Python (`M2–M3`) + فهم متحكمات K8s (`M6–M7`).',
    expectedDepth: 'Python L4 (`M2–M5`) ← L5 (`Post-M7`)؛ Go L1–L2 (`M6`) ← L4–L5 (`Post-M7`).',
    practicalEvidence: 'Python Inspector وخدمة FastAPI مختبرة (`M2–M3`) + أداة Go CLI أو مصدر Prometheus بعد M7.',
    careerRelevance: 'الحاجز التقني الحاسم بين بناة Staff (أعلى 1%) ومستخدمي YAML فقط.',
  },
  {
    id: 8,
    area: '8. هندسة الأداء وتحسين التكلفة (FinOps)',
    placementTag: 'Learn Now',
    whyItMatters: 'يربط المعمارية باتفاقيات الكمون (`p95/p99`) واقتصاديات السحابة والـ GPU (`$/req`, `$/1M tokens`) دون فواتير منفلتة.',
    whenToLearn: 'قائمة الوعي بالتكلفة M4 ← Terraform FinOps M5 ← تشبع k6 وحدود K8s في M6 ← FinOps التوكنات/GPU بعد M7.',
    prerequisites: 'القياسات والمراقبة (`M4`) + توفير السحابة/K8s (`M5`).',
    expectedDepth: 'L3–L4 نظافة التكلفة (`M4–M5`) ← L5 الأداء وضبط الأحجام (`M6–M7`) ← L6 اقتصاديات الوحدة (`Post-M7`).',
    practicalEvidence: 'تنبيه ميزانية AWS + سجل هدم نظيف (`M4–M5`) + مقارنة k6 قبل/بعد + ورقة FinOps شهرية (`M6–M7`).',
    careerRelevance: 'يظهر في 25.0% من إعلانات نخبة بنية AI وأساسي لمصداقية معماري السحابة.',
  },
  {
    id: 9,
    area: '9. بنية AI/ML التحتية وأحمال GPU وتقديم النماذج',
    placementTag: 'Specialize Later',
    whyItMatters: 'تخصص القمة (`vLLM`, `Triton`, `MIG/DCGM`, توجيه `LiteLLM`, `RDMA`) المبني على أساس متين من Linux وK8s والشبكات وFinOps.',
    whenToLearn: 'مراجعة AI SDLC الآمنة (`M1–M4`) + MCP للقراءة فقط (`M6`) ← **المراحل الرسمية A–D فقط بعد Gate R5 / تخرج M7**.',
    prerequisites: 'إتمام الأساسيات (`M1–M7`) + التخرج (`Gate R5`) + إتقان Python/Go وقياس K8s.',
    expectedDepth: 'L1–L2 استخدام AI محكوم (`Core`) ← L5–L6 تخصص بنية الذكاء الاصطناعي (`Post-M7`).',
    practicalEvidence: 'اختبار أداء LLM مقدم بعد M7 (TTFT، الإنتاجية، لوحة VRAM/DCGM، وتوجيه LiteLLM حسب التكلفة/الكمون).',
    careerRelevance: 'يتوافق مباشرة مع مسار مهندس منصات AI ← معماري البنية التحتية للذكاء الاصطناعي في القاهرة ودبي والعالم.',
  },
];

export const CAREER_DIFFERENTIATION_MATRIX_AR: CareerDifferentiationItem[] = [
  {
    tier: '1. المهندس العادي',
    depthRange: 'L1 – L2',
    coreIdentity: 'يتبع الشروحات وأوامر الذكاء الاصطناعي؛ ويعامل الأدوات كقوائم منفصلة.',
    mandatoryProofArtifacts: ['ملاحظات إتمام دورات دون اختبارات آلية أو معالجة أعطال'],
    whatSeparatesFromBelow: 'إلمام أولي فقط؛ يتعثر عند تعطل DNS أو تكرار تعطل Pod أو إخفاء الذكاء الاصطناعي لثغرة.',
  },
  {
    tier: '2. المهندس القوي (هدف Gate R0–R2)',
    depthRange: 'L3 – L4',
    coreIdentity: 'يبني APIs وحاويات ونشر K8s نظيفاً؛ ويشخّص أعطال Linux/الشبكات/K8s بشكل مستقل.',
    mandatoryProofArtifacts: ['Python System Inspector', 'HiveBox P3–4 CI/Telemetry', '8 تقارير OS/Net + 3 K8s RCA', 'ADRs #1–#3'],
    whatSeparatesFromBelow: 'يثبت التنفيذ + الشرح + استكشاف الأعطال تحت فشل محقون بدلاً من قوائم المشاهدة السلبية.',
  },
  {
    tier: '3. المهندس الأول Senior (هدف Gate R4–R5)',
    depthRange: 'L4 – L5',
    coreIdentity: 'يمتلك وحدات IaC وPull GitOps وأمن سلسلة التوريد وSLOs وتدريبات DR وFinOps من البداية للنهاية.',
    mandatoryProofArtifacts: ['مستودع التخرج المستقل M7', 'إثباتات Cosign + Kyverno', 'تدريب DR موقوت + Blameless Postmortem', 'ورقة FinOps'],
    whatSeparatesFromBelow: 'يفرض حواجز حتمية، ويستعيد انحراف الحالة/فقدان البيانات ضمن RTO/RPO، ويقيس التكلفة كمياً.',
  },
  {
    tier: '4. مهندس Staff / Principal (نخبة 1% في السوق B)',
    depthRange: 'L5 – L6',
    coreIdentity: 'مضاعف إنتاجية لعدة فرق: يبني تجريدات Golden Path بـ Go/Python ويتقن نواة Linux/K8s والموثوقية النظامية.',
    mandatoryProofArtifacts: ['أداة Go CLI / مشغل K8s أو Exporter مخصص', 'دراسة حالة كمون الذيل k6/eBPF', 'وثائق RFC عبر الفرق', 'معايير Zero-Trust للمؤسسة'],
    whatSeparatesFromBelow: '51.6% من أدوار Staff+ تتطلب Go/Rust/C++ + 46.9% تتطلب مقايضات معمارية صريحة تتجاوز YAML.',
  },
  {
    tier: '5. معماري النخبة (Platform / AI Infra Architect)',
    depthRange: 'L6 Architecture',
    coreIdentity: 'يصمم منصات متعددة المناطق وعناقيد استدلال GPU/LLM توازن الكمون والموثوقية والأمن واقتصاديات التوكن والسحابة.',
    mandatoryProofArtifacts: ['منصة تقديم AI بمستوى الإنتاج (`vLLM` + `LiteLLM` + `DCGM` + `MIG`)', 'نموذج التهديد ومصفوفة التحول عند الفشل', 'نموذج سعة التكلفة لكل مليون توكن'],
    whatSeparatesFromBelow: 'يهندس أنظمة حوسبة واستدلال موزعة كاملة مرتكزة على حدود العتاد والشبكة والعائد المالي.',
  },
];

export const THREE_MARKET_MOBILITY_MATRIX_AR: MarketMobilityTrackItem[] = [
  {
    market: 'السوق 1: العمل من داخل مصر (محلي / هجين / عن بُعد داخل مصر)',
    observed60dCount: '50 مؤهل موثق (من أصل 50)',
    roleSplit: 'Platform: 9 · SRE: 8 · DevOps: 33',
    visaAndArrangement: 'دون أي عوائق تأشيرة؛ هجين في القاهرة/الإسكندرية أو عمل عن بُعد 100% من مصر (`Powerprozesse`, `FullStack`, `Canonical`, `Henkel`, `SDG Group`, `Thndr`).',
    flightAndFrequentVisitReality: 'أعلى قرب عائلي ممكن (نفس المنطقة الزمنية UTC+2؛ سفر داخلي فقط).',
    compensationAndNetNotes: 'الرواتب غير معلنة في 50/50 إعلاناً؛ أقل تكلفة معيشة تسمح ببناء مدخرات سريعة أثناء اجتياز R0–R5.',
    strategicVerdict: 'مؤهل — منصة الانطلاق الأساسية لبوابات R0–R2 دون تأخير الانتقال.',
  },
  {
    market: 'السوق 2: العمل عن بُعد عالمياً (من مصر لكل العالم)',
    observed60dCount: '1 مؤهل + 1 EMEA بشروط (38 غير متحقق · 6 غير مؤهل)',
    roleSplit: 'الإجمالي 46 ← Platform: 10 · SRE: 20 · DevOps: 16',
    visaAndArrangement: 'توظيف عبر EOR عالمي (`Remote.com/Deel`) أو تعاقد B2B (`Jibble Group Worldwide HQ` مؤهل؛ `Abnormal EMEA` يتطلب تحقق EOR). دون انتقال جغرافي.',
    flightAndFrequentVisitReality: 'مثالي للقرب العائلي (إقامة دائمة في مصر مع دخل عابر للحدود وسفر عرضي اختياري).',
    compensationAndNetNotes: 'معايير العمل عن بُعد العالمية (`USD` / `GBP` / `EUR`) تمنح أعلى قوة شرائية في مصر؛ مع التحقق من الامتثال الضريبي للمتعاقدين.',
    strategicVerdict: 'مؤهل / بشروط — أعلى عائد استثماري بمجرد إثبات أقدمية Platform/SRE (`Gate R4–R5+`).',
  },
  {
    market: 'السوق 3أ: الانتقال الجغرافي — الخليج (الإمارات / السعودية / GCC)',
    observed60dCount: '14 مؤهل بشروط · 1 غير متحقق (من أصل 15)',
    roleSplit: 'طلب مؤسسي واستشاري مرتفع لـ DevOps / السحابة / منصات AI (`DICETEK`, `Tungsten`, `Devsinc`, `Codvo.ai`)',
    visaAndArrangement: 'حضوري/هجين؛ تأشيرات الإقامة برعاية صاحب العمل ممارسة قياسية بالسوق رغم عدم ذكرها نصاً في الإعلانات (تُؤكد في العرض).',
    flightAndFrequentVisitReality: 'أفضل نتيجة للزيارات العائلية المتكررة دولياً: رحلات مباشرة عالية التكرار ~2.5–3.5 ساعات للقاهرة/الإسكندرية — زيارات شهرية أو عطلات طويلة عملية جداً.',
    compensationAndNetNotes: '0% ضريبة دخل شخصية؛ الرواتب غير معلنة في الإعلانات المسحوبة (قارن تكلفة السكن بصافي الادخار + بدل التذاكر السنوي).',
    strategicVerdict: 'مؤهل بشروط — أقوى توازن انتقال فعلي للزيارات العائلية المتكررة لمصر.',
  },
  {
    market: 'السوق 3ب: الانتقال الجغرافي — أوروبا والمملكة المتحدة',
    observed60dCount: '37 مؤهل بشروط · 4 غير مؤهل · 3 غير متحقق (من أصل 44)',
    roleSplit: 'عمق قوي في SRE والمنصات (`Grafana Labs`, `GitLab`, `Dataiku`, `Ledgy`)',
    visaAndArrangement: 'يتطلب تأكيد رعاية تأشيرة Skilled Worker / EU Blue Card وتوضيح أيام العمل الهجين من الخارج.',
    flightAndFrequentVisitReality: 'جدوى متوسطة للزيارات المتكررة: رحلات ~3.5–5.5 ساعات لمصر؛ عملية كل 1–2 شهر إذا سمحت أيام العمل عن بُعد من الخارج.',
    compensationAndNetNotes: 'نطاقات إجمالية معلنة بالعينة: DevOps بريطانيا `GBP 60k–75k/yr`، SRE أول بريطانيا `GBP 94.5k–113.4k/yr`، DevOps ألمانيا `EUR 40k–97k/yr` (قبل ~30–45% ضرائب وإيجار).',
    strategicVerdict: 'مؤهل بشروط — نمو مهني قوي؛ تفاوض صراحةً على التأشيرة وأيام العمل السنوية من مصر.',
  },
  {
    market: 'السوق 3ج: الانتقال الجغرافي — أمريكا الشمالية وشرق آسيا (US / CA / APAC)',
    observed60dCount: '66 مؤهل بشروط · 8 غير مؤهل · 13+ غير متحقق',
    roleSplit: 'تهيمن عليه أدوار Senior/Staff/Principal SRE وPlatform وAI Infra',
    visaAndArrangement: 'حواجز تأشيرات صارمة (`H-1B/L-1/O-1`)؛ وأدوار التصاريح الأمنية/المواطنين (`8+`) غير مؤهلة صراحةً.',
    flightAndFrequentVisitReality: 'جدوى منخفضة للزيارات المتكررة: رحلات طويلة ~11–14+ ساعة وتكلفة مرتفعة وإرهاق سفر تجعل الرحلات الشهرية غير عملية.',
    compensationAndNetNotes: 'أعلى نطاقات إجمالية (`USD 115k–314k/yr` مثل `GitLab` و`Google` و`Ethos`)، يقابلها ارتفاع الضرائب والسكن والطيران.',
    strategicVerdict: 'مؤهل بشروط — أعطِ الأولوية لوظائف العمل عن بُعد العالمي (السوق 2) مع هذه الشركات قبل الانتقال الفعلي.',
  },
];

export const AI_INFRA_SPECIALIZATION_STAGES_AR: AiInfraStageItem[] = [
  {
    stage: 'المرحلة A',
    title: 'أنظمة GPU ونواة Linux وأساسيات التعريفات',
    prerequisites: 'اجتياز Gate R5 (مشروع تخرج M7) + Linux L4–L5 (`cgroups`, الحاويات، `systemd`)',
    coreTechnologies: ['NVIDIA Drivers & CUDA Toolkit', 'NVIDIA Container Toolkit', 'Kubernetes GPU Operator', 'nvidia-smi & Device Plugins'],
    engineeringFocus: 'فهم تمرير GPU من المضيف للحاوية، حساب حجم VRAM، طوبولوجيا PCIe مقابل NVLink، وأنماط فشل الحرارة وOOM.',
    measurableArtifact: 'مختبر تشخيص بيئة تشغيل حاويات GPU قابل لإعادة الإنتاج + كتيب تعافي لأعطال التعريفات.',
  },
  {
    stage: 'المرحلة B',
    title: 'تقديم النماذج الإنتاجي ومحركات الاستدلال',
    prerequisites: 'المرحلة A + Python/FastAPI L4 + قياس Prometheus (`M4–M5`)',
    coreTechnologies: ['vLLM', 'Triton Inference Server', 'PagedAttention / KV-Cache', 'Continuous Batching & Quantization'],
    engineeringFocus: 'تحسين زمن أول توكن (TTFT)، وزمن ما بين التوكنات (TPOT)، والإنتاجية (`tokens/sec`)، والضغط الخلفي للطوابير.',
    measurableArtifact: 'اختبار قياس حي يقارن ملفات التكميم والتجميع مع مدرجات الكمون (`p50/p95/p99`) واختبارات طرح الحمل.',
  },
  {
    stage: 'المرحلة C',
    title: 'جدولة GPU، العزل متعدد المستأجرين، DCGM والشبكات عالية الأداء',
    prerequisites: 'المرحلة B + Kubernetes والشبكات L5 (`M4–M6`)',
    coreTechnologies: ['MIG (Multi-Instance GPU)', 'Dynamic Resource Allocation (DRA)', 'NVIDIA DCGM Exporter + Grafana', 'مفاهيم RDMA / RoCEv2 / InfiniBand'],
    engineeringFocus: 'منع هدر GPU الخامل عبر تقسيم MIG، وتتبع إشغال SM وأخطاء ذاكرة ECC في DCGM، وتشخيص تذبذب كمون الذيل.',
    measurableArtifact: 'عرض تخصيص GPU متعدد النماذج على K8s مع تنبيهات DCGM Grafana حية + تقرير تشخيص تزاحم MIG.',
  },
  {
    stage: 'المرحلة D',
    title: 'بوابات الذكاء الاصطناعي المؤسسية، FinOps التوكنات ومعمارية الأمن',
    prerequisites: 'المراحل A–C + الأمن وسلسلة التوريد (`M6`) + سجلات ADR',
    coreTechnologies: ['توجيه LiteLLM / AI Gateway', 'FinOps التكلفة لكل 1M توكن', 'التوجيه الاحتياطي وتعدد المزودين', 'حساسية البيانات وعزل الأوامر/الأدوات'],
    engineeringFocus: 'توجيه الأحمال بين النماذج المستضافة ذاتياً والواجهات الخارجية وفق SLA الكمون، التكلفة/1M توكن، حدود PII، وقواطع الدائرة.',
    measurableArtifact: 'امتداد التخرج لمنصة AI الكاملة (`vLLM` + `LiteLLM` + `DCGM` + لوحة تكلفة/1M توكن + نموذج التهديد وADRs).',
  },
];

export const CLOUD_SECURITY_FINOPS_MATRIX_AR: CloudSecFinOpsItem[] = [
  {
    pillar: 'Cloud Security',
    stageIntroduced: 'M4 الشبكات ← M5 AWS IAM/VPC',
    controlsAndTools: 'أدوار IAM بأقل صلاحية، مصادقة CI عبر OIDC الفيدرالية (صفر مفاتيح AWS دائمة في GitHub)، شبكات فرعية خاصة، وقواعد SG/NACL صريحة.',
    failureOrAbusePrevented: 'تسريب الاعتماديات، التعرض الإداري المفتوح `0.0.0.0/0`، وتمدد نطاق الاختراق عبر الحسابات السحابية.',
    verificationGate: '`Trivy config` + تشغيل تجريبي لسياسات IAM + صفر مفاتيح AWS ثابتة.',
  },
  {
    pillar: 'Supply Chain',
    stageIntroduced: 'M3 CI ← M6 الإصدار',
    controlsAndTools: 'فصل `gitleaks` (تاريخ Git) + `Trivy fs/image` (الثغرات) + `SBOM` + تواقيع `Cosign` OCI بدون مفاتيح + `Dependabot` + تثبيت SHAs.',
    failureOrAbusePrevented: 'مفاتيح API المودعة بالكود، صور الأساس المصابة، التلاعب بوسوم الحاويات، واختطاف الإجراءات القابلة للتغيير.',
    verificationGate: 'حظر طلبات الدمج التجريبية المصابة بتسريب/ثغرة؛ والتحقق النظيف من تواقيع الصور قبل النشر.',
  },
  {
    pillar: 'Kubernetes Guardrails',
    stageIntroduced: 'M4 الفحوصات/الحدود ← M6 Kyverno',
    controlsAndTools: 'حاويات `non-root`، نظام ملفات جذر للقراءة فقط، إسقاط الصلاحيات، `ResourceQuota`، `LimitRange`، سياسة `NetworkPolicy` بالرفض الافتراضي، وسياسات `Kyverno`.',
    failureOrAbusePrevented: 'هروب الحاويات ذات الامتيازات، عواصف OOM من الجار المزعج، والتنصت الحر بين مساحات الأسماء.',
    verificationGate: 'رفض Kyverno للـ Pod ذي الصلاحيات؛ وحظر NetworkPolicy لاتصال curl غير المصرح به بين المساحات.',
  },
  {
    pillar: 'FinOps & Cost Control',
    stageIntroduced: 'قائمة M4 ← M5 Terraform ← M6 K8s ← GPU بعد M7',
    controlsAndTools: 'جرد الموارد قبل المختبر، تنبيهات ميزانية AWS (`$1/$5/$10`)، تحقق `terraform destroy`، ضبط `requests/limits` لـ K8s، واستغلال Spot/GPU.',
    failureOrAbusePrevented: 'بوابات NAT اليتيمة الصامتة (`~$32/شهر` لكل منها)، موازنات الأحمال الخاملة، وتضخيم عقد K8s/GPU.',
    verificationGate: 'تعبئة قائمة الوعي بالتكلفة + إثبات تنبيه الميزانية + ورقة تحسين التكلفة الشهرية وموارد CPU/RAM قبل/بعد.',
  },
];

export const PREREQUISITE_SEQUENCE_RULES_AR: PrerequisiteSequenceRule[] = [
  {
    rule: '1. نظام Linux ← الحاويات ← Kubernetes',
    tier: 'Essential Practical',
    learnFirst: 'العمليات، الإشارات (SIGTERM)، أنظمة الملفات، namespaces/cgroups (M2 ← M4)',
    thenUnlock: 'حاويات Docker وجدولة Kubernetes متعددة العقد (M4)',
    whyOrderMatters: 'كل حاوية وKubernetes Pod هو في النهاية عملية Linux معزولة تُجدول عبر العقد.',
    mappedStages: 'M2 (2.4-2.8) -> M4 (4.5)',
  },
  {
    rule: '2. واجهات APIs والعقود ← Cloud CLI / Console / SDK',
    tier: 'Essential Practical',
    learnFirst: 'طرق HTTP، AuthN/AuthZ، Idempotency، حدود المعدل، OpenAPI (M2–M3)',
    thenUnlock: 'واجهات AWS/GCP/Azure السحابية، استدعاءات IAM، أدوات CLI، ومزودات Terraform (M4–M5)',
    whyOrderMatters: 'الخدمات السحابية هي HTTP APIs في جوهرها؛ واللوحة وCLI وSDKs مجرد عملاء مصادَقين.',
    mappedStages: 'M2 (ext-2-1) -> M3 (FastAPI) -> M4 (4.8)',
  },
  {
    rule: '3. توجيه HTTP (Nginx) ← موازنة الأحمال ← Ingress / Mesh',
    tier: 'Essential Practical',
    learnFirst: 'توجيه Nginx Reverse Proxy بالمسار/المضيف فوق FastAPI والترويسات وTLS (جسر M3←M4)',
    thenUnlock: 'موازنات L4/L7، Ingress-Nginx، Gateway API ومفهوم Istio (M4–M6)',
    whyOrderMatters: 'افهم كيف يوجّه وكيل واحد الحركة إلى خدمة حية قبل توزيع الحركة على العنقود.',
    mappedStages: 'M3 (FastAPI) -> M4 (Nginx bridge + 4.5) -> M6 (Istio)',
  },
  {
    rule: '4. تصميم الأنظمة والطوابير غير المتزامنة ← المعماريات السحابية',
    tier: 'Conceptual',
    learnFirst: 'انعدام الحالة، نقاط الفشل الفردية SPOFs، الكاش، REST المتزامن مقابل الطوابير/DLQs (M4 قبل 4.8)',
    thenUnlock: 'المعماريات السحابية، تصميم VPC متعدد المناطق وتوسيع Kubernetes (M4–M6)',
    whyOrderMatters: 'الخدمات السحابية لا تفيد إلا بعد فهم مقايضات التوسع والموثوقية والكمون.',
    mappedStages: 'M4 (Pre-Cloud System Design) -> M5-M6 (6.4)',
  },
  {
    rule: '5. التوفير السحابي اليدوي ← Terraform IaC وKMS',
    tier: 'Essential Practical',
    learnFirst: 'إنشاء وهدم VPC وCIDR/subnets وجداول التوجيه وNAT وSG والحوسبة يدوياً (M4)',
    thenUnlock: 'وحدات Terraform المعيارية، Remote State + القفل + تشفير KMS + الفرق مع Ansible (M5)',
    whyOrderMatters: 'الإعداد اليدوي يكشف فخاخ التوجيه وIAM والفوترة فتُفهم ملفات HCL بدلاً من نسخها أعمى.',
    mappedStages: 'M4 (ext-4-1) -> M5 (5.5 + KMS)',
  },
  {
    rule: '6. الحوسبة والتخزين والشبكات الأساسية ← Serverless وتعدد السحب',
    tier: 'Conceptual',
    learnFirst: 'الأجهزة الافتراضية/الحاويات، شبكات VPC، تخزين S3/الكتلي، SQL مقابل NoSQL (M2–M5)',
    thenUnlock: 'مقايضات Serverless FaaS (البدء البارد، ENIs، الحدود) وتكافؤ AWS/GCP/Azure (M5)',
    whyOrderMatters: 'تظل Serverless خاضعة لشبكات VPC وIAM وحدود التنفيذ تحت التجريد.',
    mappedStages: 'M2-M4 Core -> M5 (ext-5-1)',
  },
  {
    rule: '7. خطوط CI/CD ← GitOps (Argo CD)',
    tier: 'Essential Practical',
    learnFirst: 'الاختبارات، التدقيق، نظافة كاش CI، gitleaks/Trivy، ومخرجات OCI غير القابلة للتعديل (M3–M5)',
    thenUnlock: 'مصالحة Pull GitOps التصريحية، التراجع، وسياسات Kyverno (M6)',
    whyOrderMatters: 'يسلّم GitOps مخرجات موثقة؛ أما الـ CI الضعيف فيؤتمت الإصدارات المعطوبة بسرعة أكبر فقط.',
    mappedStages: 'M3 (3.6-3.8) -> M6 (6.8)',
  },
  {
    rule: '8. المراقبة (القياسات/السجلات/OTel/SLOs) ← AIOps',
    tier: 'Essential Practical',
    learnFirst: 'إشارات Prometheus الذهبية، سجلات Loki + trace_id، مقاطع OTel، وميزانيات أخطاء SLO (M4–M6)',
    thenUnlock: 'تشخيصات MCP للقراءة فقط وربط حوادث AIOps بموافقة بشرية (M6)',
    whyOrderMatters: 'لا يمكن لمساعدي الذكاء الاصطناعي تشخيص أنظمة عمياء؛ يجب وجود إشارات موثوقة وحدود SLO أولاً.',
    mappedStages: 'M4 (4.6) -> M5 (5.7) -> M6 (ext-6-1)',
  },
  {
    rule: '9. أساسيات LLM ← RAG ووكلاء الذكاء الاصطناعي',
    tier: 'Conceptual',
    learnFirst: 'التوكنات، حدود السياق، نظافة الهلوسة/الأسرار (M2) + وكلاء البرمجة فوق CI (M3)',
    thenUnlock: 'معماريات RAG والوكلاء (مفاهيمي M6 ← بناء إنتاجي بعد M7)',
    whyOrderMatters: 'الوكلاء يغلفون LLMs والاسترجاع والأدوات والحواجز الحتمية؛ ومكان وكلاء الكود فوق بوابات CI.',
    mappedStages: 'M2 (ext-2-5) -> M3 (ext-3-1) -> M6 (ext-6-1) -> Post-M7',
  },
  {
    rule: '10. CI/CD والقياس ← MLOps والبنية التحتية للذكاء الاصطناعي',
    tier: 'Post-Roadmap',
    learnFirst: 'CI/CD حتمي + حاويات + K8s + مراقبة (M3–M6) ← مفهوم MLOps (M6)',
    thenUnlock: 'خطوط MLOps الإنتاجية وبنية GPU عبر vLLM/MIG/DCGM/RDMA بعد Gate R5 (ما بعد M7)',
    whyOrderMatters: 'يمدد MLOps خطوط CI/CD إلى البيانات والنماذج والانحراف، وتضاعف عناقيد GPU ضعف عادات Linux/K8s/FinOps.',
    mappedStages: 'M3-M6 Core -> Gate R5 -> Post-M7 Stages A-D',
  },
];

export const ROADMAP_2027_GAP_MATRIX_AR: DomainAuditSpec[] = [
  {
    domain: '1. الشبكات وتوجيه HTTP (Nginx ← Ingress)',
    tier: 'Essential Practical',
    placement: 'M2 (DNS/TCP-IP) -> جسر M3/M4 (Nginx) -> M4 (CIDR/NAT/TLS/LB)',
    prerequisites: 'سطر أوامر Linux (M2) + تشغيل FastAPI محلياً (M3)',
    learningObjective: 'حساب شبكات CIDR الفرعية، تهيئة Nginx reverse-proxy، وتتبع قفزات TLS/NAT/جدار الحماية.',
    practicalOrArtifact: 'Nginx proxy_pass فوق FastAPI + تتبع curl يدوي لمسار VPC/NAT/TLS.',
    assessmentCriterion: 'تتبع حزمة كامل Client->Nginx/LB->Ingress->Pod + تشخيص كسر محدد/مسار.',
  },
  {
    domain: '2. هندسة الـ API (AuthN/AuthZ، Idempotency، 429، OpenAPI)',
    tier: 'Essential Practical',
    placement: 'M2 (عميل ext-2-1) -> M3 (ext-3-1 FastAPI + pytest)',
    prerequisites: 'Python requests/json (M2) + أساسيات FastAPI (M3)',
    learningObjective: 'التمييز بين نطاقات AuthN وAuthZ، تصميم تحديثات idempotent، تحليل OpenAPI، ومعالجة حدود 429.',
    practicalOrArtifact: 'مخططات OpenAPI لـ HiveBox FastAPI + محاكاة pytest لأخطاء 401/403 و429 Retry-After و5xx.',
    assessmentCriterion: 'اجتياز اختبارات المحاكاة التي تثبت إعادة المحاولة الآمنة وعدم تسريب أي أسرار في رسائل الخطأ.',
  },
  {
    domain: '3. نواة Linux الداخلية (الإشارات، الذاكرة، cgroups، systemd)',
    tier: 'Essential Practical',
    placement: 'M2 (8 RCA + systemd/fs) -> M4 (SIGTERM + cgroups/OOM)',
    prerequisites: 'سطر أوامر Linux والوصول لجهاز RHEL الافتراضي (M2)',
    learningObjective: 'تشخيص أعطال systemd/نظام الملفات/inodes، فهم استدعاءات النظام (strace)، ومعالجة SIGTERM/OOM في الـ Pods.',
    practicalOrArtifact: '8 كتيبات RCA على RHEL + تدريب إغلاق SIGTERM اللطيف واختناق الذاكرة OOM على حاوية FastAPI.',
    assessmentCriterion: 'إثبات السبب الجذري عبر journalctl وdf -i وfree -m وdmesg وسجلات خروج K8s.',
  },
  {
    domain: '4. شبكات السحابة والأمن (VPC، التوجيه، IAM OIDC، KMS)',
    tier: 'Essential Practical',
    placement: 'M4 (VPC/NAT/SG يدوي) -> M5 (Terraform + IAM OIDC + KMS)',
    prerequisites: 'الشبكات وCIDR/TLS (M4)',
    learningObjective: 'توفير VPC/Subnets/NAT/IAM بأقل صلاحية يدوياً أولاً، ثم فرض تشفير KMS على الحالة البعيدة/S3.',
    practicalOrArtifact: 'هدم AWS يدوي موثق + خلفية Terraform S3 مشفرة بـ KMS ودور OIDC لـ CI.',
    assessmentCriterion: 'فحص Trivy config نظيف + صفر مفاتيح AWS ثابتة + تدقيق فاتورة صفرية بعد الهدم.',
  },
  {
    domain: '5. التكامل والتسليم المستمر CI/CD (الكاش، التراجع، سلسلة التوريد)',
    tier: 'Essential Practical',
    placement: 'M3 (كاش CI + gitleaks/Trivy) -> M6 (Cosign + تراجع/Canary بـ Argo CD)',
    prerequisites: 'سير عمل Git PR (M2) + FastAPI/Docker (M3)',
    learningObjective: 'تسريع البناء بأمان عبر كاش الاعتماديات والطبقات، ترقية صور OCI غير قابلة للتعديل، وتنفيذ تراجع تصريحي.',
    practicalOrArtifact: 'خط GitHub Actions بكاش + تدريبات فشل gitleaks/Trivy + تدريب تراجع Argo CD (مع إلمام Jenkinsfile).',
    assessmentCriterion: 'حظر طلبات الدمج المخالفة للأسرار/الثغرات حتمياً؛ والتحقق من رصد الانحراف والتراجع حياً.',
  },
  {
    domain: '6. قواعد البيانات وطوابير الرسائل (SQL/NoSQL وAsync DLQs)',
    tier: 'Conceptual',
    placement: 'M3 (SQL PostgreSQL مقابل Valkey + محاكاة DB) -> M4 (Queues/DLQ) -> M5 (/readyz والنسخ الاحتياطي)',
    prerequisites: 'نقاط نهاية API (M3)',
    learningObjective: 'اختيار قواعد البيانات العلائقية ACID مقابل مخازن Key-Value TTL، وREST المتزامن مقابل الطوابير/DLQs قبل نشر طبقات الحالة.',
    practicalOrArtifact: 'محاكاة خطأ DB في pytest (M3) + مذكرة مقايضة queue/DLQ (M4) + تدريب فشل Valkey/S3 في /readyz (M5).',
    assessmentCriterion: 'يثبت اختبار التكامل تدهوراً نظيفاً إلى HTTP 503 عند تعذر الوصول للكاش أو قاعدة البيانات.',
  },
  {
    domain: '7. الأنظمة الموزعة وتصميم الأنظمة (قبل السحابة ← ذو الحالة)',
    tier: 'Conceptual',
    placement: 'M4 (تصميم الأنظمة قبل السحابة قبل 4.8) -> M5 (CAP، النسخ المتماثل، التقسيم، الضغط الخلفي)',
    prerequisites: 'هندسة API ومفاهيم التخزين المؤقت (M3–M4)',
    learningObjective: 'تقييم التوسع عديم الحالة، نقاط الفشل الفردية SPOFs، الاتساق مقابل التوفر، تأخر النسخ، والتقسيم.',
    practicalOrArtifact: 'مخطط معماري قبل السحابة (M4) + ملاحظات أنماط فشل كاش/مخزن HiveBox (M5).',
    assessmentCriterion: 'تبرير سجلات ADR لاختيارات المنطقة الواحدة/انعدام الحالة ونطاقات الفشل دون شعارات جوفاء.',
  },
  {
    domain: '8. SRE والمراقبة وOTel (SLIs/SLOs، ميزانيات الأخطاء، التتبع)',
    tier: 'Essential Practical',
    placement: 'M4 (إشارات Prometheus الذهبية) -> M5 (Loki trace_id + مفهوم OTel) -> M6 (ميزانية الأخطاء + الحوادث + DR)',
    prerequisites: 'API يعمل على K8s (M4)',
    learningObjective: 'حساب ميزانيات الأخطاء وتنبيهات الاحتراق، إدارة دورة الحوادث وتقارير ما بعد الحادث بدون لوم، والتمييز بين trace_id وOTel spans.',
    practicalOrArtifact: 'قواعد تنبيه Prometheus SLO + سياسة ميزانية الأخطاء + عزل trace_id في Loki + تدريب DR موقوت + Postmortem.',
    assessmentCriterion: 'انطلاق التنبيه عند حقن الكمون/5xx؛ وقياس RTO/RPO وعزل السبب عبر معرف التتبع.',
  },
  {
    domain: '9. المنصات، تعدد السحب، عمليات AI والتخصصات',
    tier: 'Advanced Awareness',
    placement: 'M5 (تعدد السحب/Serverless/Ansible) -> M6 (مفاهيم Istio/AIOps/MLOps/RAG) -> M7 (Golden Path) -> ما بعد M7',
    prerequisites: 'بوابات M1–M6 الأساسية + Gate R5 لما بعد M7',
    learningObjective: 'مقارنة AWS/GCP/Azure، بناء قالب Golden Path خفيف في M7، وتأجيل Backstage/Crossplane/vLLM لما بعد M7.',
    practicalOrArtifact: 'جدول AWS<->GCP<->Azure (M5) + قالب بدء CI/Kustomize (M7)؛ وبناء GPU/RAG/IDP حصراً بعد M7.',
    assessmentCriterion: 'اجتياز تخرج Gate R5 دون تشعب الأدوات مع استيعاب متطلبات تخصصات ما بعد M7.',
  },
];

export const FOUNDATIONAL_GAPS_MATRIX_AR = [
  { foundation: 'النموذج الذهني لـ HTTP وDNS وTCP/IP وAPIs قبل السحابة', placement: 'مراجعة الوحدة 1 ← الوحدة 2 المسار ب (`ext-2-1`)', depth: 'مفاهيمي + تتبع تدفق curl/dig/ss (يحافظ على رشاقة M2)' },
  { foundation: 'مكتبات Python الست + Subprocess الآمن + أسرار اليوم الأول + 8 أعطال Linux/الشبكات', placement: 'الوحدة 2 المسار أ + ب (`ext-2-2..2-4`)', depth: 'عملي أساسي على RHEL (فحص venv/pip بشكل مستقل)' },
  { foundation: 'API AuthN/AuthZ وIdempotency و429 وOpenAPI ومدخل SQL/NoSQL', placement: 'الوحدة 3 المسار ب (`ext-3-1`) + HiveBox P3', depth: 'عملي أساسي (FastAPI + محاكاة pytest HTTP/DB) + كاش CI' },
  { foundation: 'توجيه Nginx HTTP ← تصميم الأنظمة قبل السحابة والطوابير غير المتزامنة', placement: 'جسر الوحدة 3←4 والوحدة 4 (`ext-4-1`) قبل سحابة 4.8', depth: 'عملي أساسي Nginx->FastAPI + مفاهيمي لتصميم الأنظمة وDLQ' },
  { foundation: 'CIDR/الشبكات الفرعية وجداول التوجيه وNAT وTLS + توفير وهدم AWS يدوياً', placement: 'الوحدة 4 المسار ب (`ext-4-1`) حصراً قبل Terraform (M5)', depth: 'عملي أساسي لدورة VPC/VM/S3 يدوياً + K8s SIGTERM/cgroups' },
  { foundation: 'Terraform + تشفير KMS + الأنظمة الموزعة وتعدد السحب/Serverless/Ansible', placement: 'الوحدة 5 المسار ب (`ext-5-1`)', depth: 'عملي أساسي KMS/State/Readyz + مفاهيمي CAP/Parity/Serverless' },
  { foundation: 'Loki trace_id + مفاهيم OpenTelemetry ← SLOs وميزانيات الأخطاء والحوادث وDR', placement: 'الوحدة 5 ← الوحدة 6 (`ext-6-1`)', depth: 'عملي أساسي SLOs/DR/Postmortem + مفاهيمي OTel/Istio/AIOps/MLOps/RAG' },
  { foundation: 'قالب Golden Path خفيف وحدود بوابة ما بعد M7', placement: 'تخرج الوحدة 7 (`ext-7-1` / Gate R5) ← ما بعد M7', depth: 'عملي أساسي لقالب البدء؛ وبناء GPU/vLLM/Backstage بعد الخارطة' },
];

export const OUT_OF_SCOPE_FOR_FOUNDATION_AR = [
  'جدولة عناقيد GPU أو تقسيم MIG أو شبكات CUDA / RDMA (تخصص ما بعد بوابة Gate R5)',
  'تدريب النماذج أو الضبط الدقيق أو التقديم عبر vLLM / Triton (تخصص ما بعد بوابة Gate R5)',
  'بوابات المطورين الثقيلة (Backstage) أو لوحات تحكم Crossplane خلال الوحدات الأساسية M2–M5',
  'بناء مشغلات Kubernetes مخصصة بلغة Go أو إدارة شبكات خدمات متعددة العناقيد أثناء الأساسيات',
  'Docker Compose كمتطلب لإغلاق الوحدة 2 (مستبعد صراحةً من القسم الرسمي 2.8)',
  'تأجيل الجاهزية الأولية لوظائف DevOps حتى إنهاء تخصص البنية التحتية للذكاء الاصطناعي',
];

export const SPRINT_CLOSURE_INVENTORY_AR: SprintClosureItem[] = [
  {
    phase: 'P0',
    deliverable: 'دفتر التقدم ذو الأبعاد الخمسة، فصل خط الأساس، بوابة AI في M1 والأساسيات التشغيلية في M2',
    websiteStatus: 'Completed',
    learnerStatusNote: 'M1 يحتاج مراجعة (امتداد 1.1) · M2 قيد التنفيذ · HiveBox P1 يحتاج مراجعة / P2 مكتمل (CLI)',
    evidenceAnchor: '/sre-dev + /foundations/module-01..02',
  },
  {
    phase: 'P1-A',
    deliverable: 'امتدادات الوحدات 3–4، مواصفات HiveBox P1–P4، بوابات الأدلة المهنية (R0–R5) وأرشيف السوق',
    websiteStatus: 'Completed',
    learnerStatusNote: 'M3–M4 لم تبدأ (مقفلة خلف إغلاق Gate R0)',
    evidenceAnchor: '/foundations/module-03..04 + /sre-dev/career-readiness',
  },
  {
    phase: 'P1-B',
    deliverable: 'امتدادات الوحدات 5–7، مخطط HiveBox P5–P7، مشروع التخرج المستقل M7، مقياس L1–L6، خريطة الكفاءات الـ 9 وحركية 3 أسواق',
    websiteStatus: 'Completed',
    learnerStatusNote: 'M5–M7 لم تبدأ (مقفلة تسلسلياً بعد M4 / Gate R2)',
    evidenceAnchor: '/foundations/module-05..07 + /projects/hivebox + /sre-dev/platform-and-sre',
  },
  {
    phase: 'P2',
    deliverable: 'مسار بنية الذكاء الاصطناعي بعد M7 (المراحل A–D)، مصفوفة أمن السحابة وFinOps والتحقق النهائي',
    websiteStatus: 'Completed',
    learnerStatusNote: 'ما بعد M7 مؤجل — يُفتح فقط بعد اجتياز Gate R5 (مشروع تخرج الوحدة 7)',
    evidenceAnchor: '/sre-dev/ai-infrastructure + /sre-dev/cloud-security-finops',
  },
];
