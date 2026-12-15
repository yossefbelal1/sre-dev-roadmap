import React from 'react';
import Translate, { translate } from '@docusaurus/Translate';

export const AiSdlcGateDiagram: React.FC = () => (
  <div
    className="sre-diagram-card"
    role="figure"
    aria-label={translate({
      id: 'sreDev.diagrams.aiSdlc.aria',
      message: 'AI-Assisted SDLC with Human Approval Gates',
    })}
  >
    <div className="sre-diagram-title">
      <Translate id="sreDev.diagrams.aiSdlc.title">
        AI-Assisted SDLC &amp; Human Engineering Ownership
      </Translate>
    </div>
    <svg viewBox="0 0 820 190" style={{ width: '100%', height: 'auto', maxWidth: 820, display: 'block', margin: '0 auto', direction: 'ltr' }}>
      <defs>
        <marker id="sreArrow" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto">
          <path d="M0,0 L8,3 L0,6 Z" fill="#64a725" />
        </marker>
      </defs>
      {[
        { x: 10, title: '1. Requirements', sub: 'Constraints & Criteria', gate: 'Human Lead' },
        { x: 175, title: '2. AI Draft', sub: 'Code / Config / Test', gate: 'Probabilistic' },
        { x: 340, title: '3. Human Review', sub: 'Diff, Secrets & Perms', gate: 'Approval Gate' },
        { x: 505, title: '4. Verify Paths', sub: 'Logs, Tests, Failures', gate: 'Deterministic' },
        { x: 670, title: '5. Operate', sub: 'Monitor & Troubleshoot', gate: 'Owner Accountable' },
      ].map((n, i) => (
        <g key={n.title}>
          <rect
            x={n.x}
            y="24"
            width="140"
            height="128"
            rx="10"
            fill={i === 2 ? '#eef7e6' : '#ffffff'}
            stroke={i === 2 ? '#64a725' : '#8b949e'}
            strokeWidth={i === 2 ? '2.5' : '1.5'}
          />
          <text x={n.x + 70} y="54" textAnchor="middle" fontSize="13" fontWeight="700" fill="#1c1e21">
            {n.title}
          </text>
          <text x={n.x + 70} y="82" textAnchor="middle" fontSize="11.5" fill="#4f5660">
            {n.sub}
          </text>
          <rect x={n.x + 14} y="106" width="112" height="26" rx="6" fill={i === 2 ? '#64a725' : '#303846'} />
          <text x={n.x + 70} y="123" textAnchor="middle" fontSize="10.5" fontWeight="600" fill="#ffffff">
            {n.gate}
          </text>
          {i < 4 && (
            <line
              x1={n.x + 142}
              y1="88"
              x2={n.x + 171}
              y2="88"
              stroke="#64a725"
              strokeWidth="2.5"
              markerEnd="url(#sreArrow)"
            />
          )}
        </g>
      ))}
    </svg>
  </div>
);

export const HttpRequestFlowDiagram: React.FC = () => (
  <div
    className="sre-diagram-card"
    role="figure"
    aria-label={translate({
      id: 'sreDev.diagrams.httpFlow.aria',
      message: 'Module 2 HTTP, DNS, REST and API Failure Path',
    })}
  >
    <div className="sre-diagram-title">
      <Translate id="sreDev.diagrams.httpFlow.title">
        API / Network Request Flow &amp; Diagnostic Checkpoints
      </Translate>
    </div>
    <svg viewBox="0 0 820 205" style={{ width: '100%', height: 'auto', maxWidth: 820, display: 'block', margin: '0 auto', direction: 'ltr' }}>
      <defs>
        <marker id="reqArr" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto">
          <path d="M0,0 L8,3 L0,6 Z" fill="#64a725" />
        </marker>
      </defs>
      {[
        { x: 12, label: 'Python Client', sub: 'requests + timeout', check: 'Exit Code / Logs' },
        { x: 214, label: 'DNS + TCP/TLS', sub: 'Name -> IP :443', check: 'dig / ss / Firewall' },
        { x: 416, label: 'REST API Server', sub: 'Method + Headers + Auth', check: '2xx / 4xx / 5xx' },
        { x: 618, label: 'JSON Validate', sub: 'Schema & Missing Fields', check: 'Retry / Backoff' },
      ].map((b, i) => (
        <g key={b.label}>
          <rect x={b.x} y="24" width="184" height="145" rx="10" fill="#ffffff" stroke="#64a725" strokeWidth="1.8" />
          <text x={b.x + 92} y="54" textAnchor="middle" fontSize="13.5" fontWeight="700" fill="#1c1e21">
            {b.label}
          </text>
          <text x={b.x + 92} y="82" textAnchor="middle" fontSize="11.5" fill="#4f5660">
            {b.sub}
          </text>
          <rect x={b.x + 14} y="108" width="156" height="36" rx="6" fill="#f3f6f0" stroke="#c5d9b2" />
          <text x={b.x + 92} y="130" textAnchor="middle" fontSize="11" fontWeight="600" fill="#3b6e12">
            {b.check}
          </text>
          {i < 3 && (
            <line
              x1={b.x + 186}
              y1="92"
              x2={b.x + 210}
              y2="92"
              stroke="#64a725"
              strokeWidth="2.4"
              markerEnd="url(#reqArr)"
            />
          )}
        </g>
      ))}
    </svg>
  </div>
);

export const HiveBoxLeanFlowDiagram: React.FC = () => (
  <div
    className="sre-diagram-card"
    role="figure"
    aria-label={translate({
      id: 'sreDev.diagrams.hiveboxFlow.aria',
      message: 'HiveBox Phases 3-4 CI Security Gates and Kind Telemetry Architecture',
    })}
  >
    <div className="sre-diagram-title">
      <Translate id="sreDev.diagrams.hiveboxFlow.title">
        HiveBox Phases 3-4: Separated CI Security Gates &amp; Operational Telemetry Path
      </Translate>
    </div>
    <svg viewBox="0 0 820 205" style={{ width: '100%', height: 'auto', maxWidth: 820, display: 'block', margin: '0 auto', direction: 'ltr' }}>
      <defs>
        <marker id="hbArr" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto">
          <path d="M0,0 L8,3 L0,6 Z" fill="#64a725" />
        </marker>
      </defs>
      {[
        { x: 10, label: 'Git PR + Lint', sub: 'Ruff + Hadolint + pytest', tag: 'Fail on 5xx/stale mock' },
        { x: 214, label: 'Security Gates', sub: 'gitleaks + Trivy (fs/img/cfg)', tag: '0 Secrets · 0 Crit CVEs' },
        { x: 418, label: 'Kind + Ingress', sub: 'FastAPI Pods + Probes', tag: 'Configurable Freshness' },
        { x: 622, label: 'Prom + Grafana', sub: '/metrics Telemetry Panel', tag: 'Latency · 5xx · Stale Age' },
      ].map((b, i) => (
        <g key={b.label}>
          <rect x={b.x} y="24" width="184" height="145" rx="10" fill="#ffffff" stroke={i === 1 ? '#0d47a1' : '#64a725'} strokeWidth="1.8" />
          <text x={b.x + 92} y="54" textAnchor="middle" fontSize="13.5" fontWeight="700" fill="#1c1e21">
            {b.label}
          </text>
          <text x={b.x + 92} y="82" textAnchor="middle" fontSize="11" fill="#4f5660">
            {b.sub}
          </text>
          <rect x={b.x + 12} y="108" width="160" height="36" rx="6" fill={i === 1 ? '#e3f2fd' : '#eef7e6'} stroke={i === 1 ? '#90caf9' : '#a5d6a7'} />
          <text x={b.x + 92} y="130" textAnchor="middle" fontSize="10.5" fontWeight="600" fill={i === 1 ? '#0d47a1' : '#1b5e20'}>
            {b.tag}
          </text>
          {i < 3 && (
            <line
              x1={b.x + 186}
              y1="92"
              x2={b.x + 210}
              y2="92"
              stroke="#64a725"
              strokeWidth="2.4"
              markerEnd="url(#hbArr)"
            />
          )}
        </g>
      ))}
    </svg>
  </div>
);

export const ProgressSeparationDiagram: React.FC = () => (
  <div
    className="sre-diagram-card"
    role="figure"
    aria-label={translate({
      id: 'sreDev.diagrams.progressSep.aria',
      message: 'Strict Progression Sequence and Module 7 Gate',
    })}
  >
    <div className="sre-diagram-title">
      <Translate id="sreDev.diagrams.progressSep.title">
        Locked Progression Sequence: Core Engineering -&gt; Employability -&gt; Platform -&gt; AI Infra
      </Translate>
    </div>
    <svg viewBox="0 0 820 175" style={{ width: '100%', height: 'auto', maxWidth: 820, display: 'block', margin: '0 auto', direction: 'ltr' }}>
      <defs>
        <marker id="seqArr" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto">
          <path d="M0,0 L8,3 L0,6 Z" fill="#64a725" />
        </marker>
      </defs>
      {[
        { x: 10, t: '1. Core M1-M4', s: 'Linux/Net/API/K8s', b: 'Gates R0 -> R2' },
        { x: 175, t: '2. Core M5-M6', s: 'Terraform/GitOps/SRE', b: 'Gates R3 -> R4' },
        { x: 340, t: '3. M7 Capstone', s: 'Standalone Platform', b: 'Gate R5 (Core Lock)' },
        { x: 505, t: '4. Platform Depth', s: 'IDP / Crossplane / Org', b: 'Senior Platform' },
        { x: 670, t: '5. AI Infra (A-D)', s: 'vLLM/DCGM/RDMA', b: 'Post-M7 Only' },
      ].map((n, i) => (
        <g key={n.t}>
          <rect
            x={n.x}
            y="22"
            width="140"
            height="124"
            rx="10"
            fill={i === 2 ? '#eef7e6' : i === 4 ? '#f3e5f5' : '#ffffff'}
            stroke={i === 2 ? '#64a725' : i === 4 ? '#7b1fa2' : '#8b949e'}
            strokeWidth={i === 2 ? '2.4' : '1.5'}
          />
          <text x={n.x + 70} y="50" textAnchor="middle" fontSize="12.5" fontWeight="700" fill="#1c1e21">
            {n.t}
          </text>
          <text x={n.x + 70} y="76" textAnchor="middle" fontSize="11" fill="#4f5660">
            {n.s}
          </text>
          <rect x={n.x + 12} y="98" width="116" height="28" rx="6" fill={i === 4 ? '#6a1b9a' : i === 2 ? '#64a725' : '#303846'} />
          <text x={n.x + 70} y="116" textAnchor="middle" fontSize="10.5" fontWeight="600" fill="#ffffff">
            {n.b}
          </text>
          {i < 4 && (
            <line
              x1={n.x + 142}
              y1="84"
              x2={n.x + 171}
              y2="84"
              stroke="#64a725"
              strokeWidth="2.4"
              markerEnd="url(#seqArr)"
            />
          )}
        </g>
      ))}
    </svg>
  </div>
);

export const DependencySequenceDiagram: React.FC = () => (
  <div
    className="sre-diagram-card"
    role="figure"
    aria-label={translate({
      id: 'sreDev.diagrams.depSeq.aria',
      message: 'Dependency-First 2027 Learning Sequence',
    })}
  >
    <div className="sre-diagram-title">
      <Translate id="sreDev.diagrams.depSeq.title">
        2027 Dependency-First Sequence (Right-Sized for 5-8 Month Core Readiness)
      </Translate>
    </div>
    <svg viewBox="0 0 820 235" style={{ width: '100%', height: 'auto', maxWidth: 820, display: 'block', margin: '0 auto', direction: 'ltr' }}>
      <defs>
        <marker id="depArr" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto">
          <path d="M0,0 L8,3 L0,6 Z" fill="#64a725" />
        </marker>
      </defs>
      {[
        { x: 10, y: 18, t: 'M1-M2: Core OS & CLI', s: 'Linux · 8 RCA · Python · Git', next: 'Gate R0 (Lean M2)' },
        { x: 215, y: 18, t: 'M3: APIs + Data + CI', s: 'AuthZ/429 · SQL/NoSQL · Cache', next: 'gitleaks · Trivy · Gate R1' },
        { x: 420, y: 18, t: 'M4: Nginx -> Design -> Cloud', s: 'SysDesign · Queues · Manual VPC', next: 'Kind · SIGTERM · Gate R2' },
        { x: 625, y: 18, t: 'M5: IaC + KMS + Distrib', s: 'Terraform · CAP · OTel · Multi-Cloud', next: 'Loki trace_id · Gate R3' },
        { x: 112, y: 130, t: 'M6: SRE + GitOps', s: 'Error Budgets · Argo CD · Istio*', next: 'AIOps/MLOps/RAG* · Gate R4' },
        { x: 342, y: 130, t: 'M7: Standalone Capstone', s: '11 Deliverables + Golden Path', next: 'Gate R5 (First Job Ready)' },
        { x: 572, y: 130, t: 'Post-M7 Specializations', s: 'vLLM/DCGM · MLOps · Go/IDP', next: 'Stages A-D (*Conceptual in M6)' },
      ].map((b, i) => (
        <g key={b.t}>
          <rect
            x={b.x}
            y={b.y}
            width="185"
            height="86"
            rx="9"
            fill={b.y > 100 && i === 6 ? '#f3e5f5' : '#ffffff'}
            stroke={b.y > 100 && i === 6 ? '#7b1fa2' : '#64a725'}
            strokeWidth="1.7"
          />
          <text x={b.x + 92} y={b.y + 24} textAnchor="middle" fontSize="11.5" fontWeight="700" fill="#1c1e21">
            {b.t}
          </text>
          <text x={b.x + 92} y={b.y + 44} textAnchor="middle" fontSize="10" fill="#4f5660">
            {b.s}
          </text>
          <rect x={b.x + 10} y={b.y + 54} width="165" height="22" rx="5" fill={b.y > 100 && i === 6 ? '#6a1b9a' : '#eef7e6'} />
          <text x={b.x + 92} y={b.y + 69} textAnchor="middle" fontSize="9.8" fontWeight="600" fill={b.y > 100 && i === 6 ? '#ffffff' : '#1b5e20'}>
            -&gt; {b.next}
          </text>
          {i < 3 && (
            <line x1={b.x + 186} y1={b.y + 43} x2={b.x + 212} y2={b.y + 43} stroke="#64a725" strokeWidth="2.2" markerEnd="url(#depArr)" />
          )}
          {b.y > 100 && i < 6 && (
            <line x1={b.x + 186} y1={b.y + 43} x2={b.x + 227} y2={b.y + 43} stroke="#64a725" strokeWidth="2.2" markerEnd="url(#depArr)" />
          )}
        </g>
      ))}
    </svg>
  </div>
);
