import React from 'react';
import {
  CheckCircle2,
  AlertTriangle,
  Cpu,
  MessageSquareText,
  Scale,
  ArrowRight
} from 'lucide-react';
import { ForensicReason } from '../types';

interface DualEvidenceSectionProps {
  realEvidence?: ForensicReason[];
  fakeEvidence?: ForensicReason[];
  technicalExplanation?: string;
  laymanExplanation?: string;
  verdictLabel?: string;
}

export default function DualEvidenceSection({
  realEvidence = [],
  fakeEvidence = [],
  technicalExplanation,
  laymanExplanation,
  verdictLabel,
}: DualEvidenceSectionProps) {
  const hasReal = realEvidence.length > 0;
  const hasFake = fakeEvidence.length > 0;

  return (
    <div className="dual-evidence-wrapper">
      {/* Header */}
      <div className="dual-evidence-header">
        <div className="flex items-center gap-2">
          <Scale size={18} className="text-cyan" />
          <h3>FORENSIC TRANSPARENCY · DUAL REAL &amp; FAKE TECHNICAL EVIDENCE</h3>
        </div>
        {verdictLabel && (
          <span className="cyber-mono text-xs badge-chip">
            OUTCOME CLASS: <strong>{verdictLabel}</strong>
          </span>
        )}
      </div>

      {/* Step 1: Side-by-Side Technical Evidence */}
      <div className="dual-evidence-grid">
        {/* Left: Technical Evidence Supporting Authentic / Real */}
        <div className="evidence-column evidence-col-real">
          <div className="evidence-col-header">
            <div className="flex items-center gap-2">
              <CheckCircle2 size={17} className="text-lime" />
              <h4>Technical Evidence Supporting Authentic / Real</h4>
            </div>
            <span className="evidence-count-badge badge-real">{realEvidence.length} signals</span>
          </div>

          {hasReal ? (
            <div className="evidence-list">
              {realEvidence.map((item, idx) => (
                <div key={`real-${idx}`} className="evidence-item-card item-real">
                  <div className="evidence-item-top">
                    <span className="evidence-metric-name">{item.signal}</span>
                    <span className="evidence-value-pill pill-real">{item.value}</span>
                  </div>
                  <div className="evidence-status-tag tag-real">STATUS: {item.status}</div>
                  <p className="evidence-tech-note">{item.detail}</p>
                </div>
              ))}
            </div>
          ) : (
            <div className="evidence-empty-note">
              No strong natural authenticity signatures passed calibration checks on this file.
            </div>
          )}
        </div>

        {/* Right: Technical Evidence Indicating Fake / AI Synthesis */}
        <div className="evidence-column evidence-col-fake">
          <div className="evidence-col-header">
            <div className="flex items-center gap-2">
              <AlertTriangle size={17} className="text-magenta" />
              <h4>Technical Evidence Indicating Fake / AI-Generated</h4>
            </div>
            <span className="evidence-count-badge badge-fake">{fakeEvidence.length} signals</span>
          </div>

          {hasFake ? (
            <div className="evidence-list">
              {fakeEvidence.map((item, idx) => (
                <div key={`fake-${idx}`} className="evidence-item-card item-fake">
                  <div className="evidence-item-top">
                    <span className="evidence-metric-name">{item.signal}</span>
                    <span className="evidence-value-pill pill-fake">{item.value}</span>
                  </div>
                  <div className="evidence-status-tag tag-fake">STATUS: {item.status}</div>
                  <p className="evidence-tech-note">{item.detail}</p>
                </div>
              ))}
            </div>
          ) : (
            <div className="evidence-empty-note">
              No synthetic manipulation anomalies crossed forensic risk thresholds on this file.
            </div>
          )}
        </div>
      </div>

      {/* Step 1b: Technical Signal Formula Summary */}
      {technicalExplanation && (
        <div className="technical-formula-strip">
          <div className="formula-label">
            <Cpu size={15} className="text-cyan" />
            <span className="cyber-mono text-xs">TECHNICAL DECISION BASIS</span>
          </div>
          <p className="formula-body">{technicalExplanation}</p>
        </div>
      )}

      {/* Step 2: Plain-English Layman Conclusion pointing back to Evidence */}
      {laymanExplanation && (
        <div className="layman-conclusion-box">
          <div className="layman-header">
            <MessageSquareText size={18} className="text-cyan" />
            <div>
              <h4>HOW VERISIGHT REACHED THIS CONCLUSION (IN PLAIN ENGLISH)</h4>
              <span className="text-xs text-muted">
                Connecting the technical measurements above to the final verdict
              </span>
            </div>
            <ArrowRight size={16} className="text-cyan hidden-mobile ml-auto" />
          </div>
          <p className="layman-body-text">{laymanExplanation}</p>
        </div>
      )}
    </div>
  );
}
