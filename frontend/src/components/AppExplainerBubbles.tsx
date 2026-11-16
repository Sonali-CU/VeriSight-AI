import React, { useState } from 'react';
import {
  ShieldCheck,
  Sparkles,
  Activity,
  Scan,
  Bookmark,
  Layers,
  HelpCircle,
  X,
  Info
} from 'lucide-react';

interface ExplainerItem {
  id: string;
  icon: React.ReactNode;
  title: string;
  shortDesc: string;
  fullDesc: string;
  color: 'cyan' | 'magenta' | 'lime' | 'purple' | 'amber';
  bullets: string[];
}

const EXPLAINER_BUBBLES: ExplainerItem[] = [
  {
    id: 'what-is-verisight',
    icon: <ShieldCheck size={16} />,
    title: 'What is VeriSight AI?',
    shortDesc: 'Multimodal Deepfake & GenAI Shield',
    fullDesc:
      'VeriSight AI is a comprehensive forensic cyber defense platform. It inspects digital media bitstreams—images, video sequences, and speech audio—to detect whether they were created by a real human or generated/manipulated by artificial intelligence.',
    color: 'cyan',
    bullets: [
      'Scans for traditional FaceSwaps and modern Generative AI (Diffusion, ElevenLabs).',
      'Runs 100% locally on CPU without sending your private files to third-party clouds.',
      'Generates court-ready forensic reports and cryptographic chain of custody.'
    ]
  },
  {
    id: 'genai-diffusion',
    icon: <Sparkles size={16} />,
    title: 'How It Catches GenAI Images',
    shortDesc: '2D FFT Frequency Decay Law',
    fullDesc:
      'Modern AI generators (Midjourney, DALL-E 3, Flux) create seamless portraits with no cut-and-paste seams. VeriSight AI inspects their 2D Fourier frequency spectrum. Natural camera lenses obey a 1/f physical energy drop. Diffusion models disrupt this with telltale high-frequency upsampling artifacts.',
    color: 'magenta',
    bullets: [
      'EfficientNet-B0 scans for facial boundary blur and pixel warping.',
      '2D Fast Fourier Transform (FFT) reveals microscopic noise lattice patterns.',
      'Grad-CAM heatmaps highlight suspicious facial zones in bright glowing red.'
    ]
  },
  {
    id: 'wav2vec-speech',
    icon: <Activity size={16} />,
    title: 'Wav2Vec 2.0 Speech Forensics',
    shortDesc: 'Dual-Domain Acoustic Ensemble',
    fullDesc:
      'Voice cloning tools (like ElevenLabs) can mimic any executive or politician. VeriSight fuses a 64-band Log-Mel 2D-CNN with the 94.3-million-parameter Wav2Vec 2.0 foundation model to catch spectral voids and neural vocoder phase discontinuities.',
    color: 'lime',
    bullets: [
      'Log-Mel CNN evaluates frequency bands between 0 Hz and 8 kHz in < 25 ms.',
      'Wav2Vec 2.0 extracts deep contextual speech embeddings from raw waveforms.',
      'Flags synthetic vocoder indicators above 7.2 kHz commonly left by TTS engines.'
    ]
  },
  {
    id: 'biological-blink',
    icon: <Scan size={16} />,
    title: 'Biological Eye-Blink Telemetry',
    shortDesc: 'Natural Human Behavior Tracking',
    fullDesc:
      'Real humans spontaneously blink 15 to 20 times per minute. Most deepfake video avatars fail to replicate natural blink frequency and duration. VeriSight tracks 468 3D facial landmarks using MediaPipe to calculate Eye Aspect Ratio (EAR) across time.',
    color: 'amber',
    bullets: [
      'Monitors vertical eyelid distance against horizontal eye length.',
      'Catches synthetic avatars that either never blink or have abnormal eye geometry.',
      'Mouth Aspect Ratio (MAR) checks if lip motion matches spoken audio energy.'
    ]
  },
  {
    id: 'late-fusion',
    icon: <Layers size={16} />,
    title: 'Calibrated Late Fusion',
    shortDesc: 'Asymmetric Attack Protection',
    fullDesc:
      'Attackers often overlay a cloned voice onto authentic video footage. VeriSight combines the Visual stream (35%), Temporal stream (35%), and Audio stream (30%). If a video has no audio, it dynamically re-normalizes to 50% Visual / 50% Temporal without crashing.',
    color: 'purple',
    bullets: [
      'Eliminates unimodal blindspots against voice-dubbed or face-swapped video.',
      'Prevents false alarms caused by social media video compression.',
      'Scores between 44% and 56% are labeled INCONCLUSIVE for human review.'
    ]
  },
  {
    id: 'crypto-chain',
    icon: <Bookmark size={16} />,
    title: 'Courtroom Chain of Custody',
    shortDesc: 'SHA-256 Tamper-Proof Hashing',
    fullDesc:
      'In digital investigations, evidence is only valid if you can prove it was never tampered with. The moment you upload a file, VeriSight generates an immutable 256-bit cryptographic digest (SHA-256) permanently tied to the forensic analysis timestamp.',
    color: 'cyan',
    bullets: [
      'Guarantees the file was not modified or corrupted during evaluation.',
      'Exports verifiable JSON receipts with model weight hashes.',
      'One-click SHA-256 checksum copy for forensic reports.'
    ]
  }
];

export default function AppExplainerBubbles() {
  const [activeBubble, setActiveBubble] = useState<ExplainerItem | null>(null);

  return (
    <div className="explainer-bubbles-container">
      <div className="explainer-bubbles-header">
        <div className="flex items-center gap-2">
          <Info size={16} className="text-cyan animate-pulse" />
          <span className="cyber-mono text-xs font-bold text-white tracking-wider">
            QUICK APP EXPLAINERS · CLICK ANY BUBBLE FOR PLAIN-ENGLISH INSIGHTS
          </span>
        </div>
        <span className="text-xs text-muted cyber-mono">6 CORE FORENSIC PILLARS</span>
      </div>

      <div className="explainer-bubbles-grid">
        {EXPLAINER_BUBBLES.map((bubble) => {
          const isSelected = activeBubble?.id === bubble.id;
          return (
            <button
              key={bubble.id}
              type="button"
              className={`explainer-bubble-pill bubble-${bubble.color} ${isSelected ? 'active' : ''}`}
              onClick={() => setActiveBubble(isSelected ? null : bubble)}
              title={`Click to learn: ${bubble.title}`}
            >
              <div className="bubble-icon-wrap">{bubble.icon}</div>
              <div className="bubble-text-wrap">
                <span className="bubble-title">{bubble.title}</span>
                <span className="bubble-subtitle">{bubble.shortDesc}</span>
              </div>
            </button>
          );
        })}
      </div>

      {/* Expanded Explainer Modal / Card */}
      {activeBubble && (
        <div className="explainer-popover-card">
          <div className="popover-header">
            <div className="flex items-center gap-2">
              <div className={`popover-badge badge-${activeBubble.color}`}>
                {activeBubble.icon}
              </div>
              <div>
                <h4 className="popover-title">{activeBubble.title}</h4>
                <span className="popover-subtitle cyber-mono">{activeBubble.shortDesc}</span>
              </div>
            </div>
            <button
              className="popover-close-btn"
              onClick={() => setActiveBubble(null)}
              title="Close explanation"
            >
              <X size={16} />
            </button>
          </div>

          <p className="popover-body-text">{activeBubble.fullDesc}</p>

          <div className="popover-bullets">
            {activeBubble.bullets.map((b, i) => (
              <div key={i} className="popover-bullet-row">
                <span className="bullet-dot">•</span>
                <span>{b}</span>
              </div>
            ))}
          </div>

          <div className="popover-footer">
            <span className="cyber-mono text-xs text-muted">
              Forensic Guidance · VeriSight AI v2.2
            </span>
            <button
              className="popover-dismiss-btn"
              onClick={() => setActiveBubble(null)}
            >
              Got it
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
