import React, { useState } from 'react';
import {
  X,
  HelpCircle,
  Activity,
  Scan,
  Waves,
  Eye,
  Layers,
  ShieldCheck,
  CheckCircle2,
  Info,
  Radio,
  BarChart2
} from 'lucide-react';

interface ForensicGuideModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export default function ForensicGuideModal({ isOpen, onClose }: ForensicGuideModalProps) {
  const [activeCategory, setActiveCategory] = useState<'buttons' | 'graphs' | 'models' | 'verdicts'>('buttons');

  if (!isOpen) return null;

  return (
    <div className="telemetry-modal-backdrop" onClick={onClose}>
      <div className="telemetry-modal-card forensic-guide-card" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="modal-header">
          <div className="flex items-center gap-2">
            <HelpCircle size={22} className="text-cyan" />
            <div>
              <h2 className="text-lg font-bold text-white tracking-wide">VERISIGHT AI · FORENSIC & UI GUIDE</h2>
              <p className="text-xs text-muted cyber-mono">Comprehensive Explanations of All Features, Buttons & Visualizations</p>
            </div>
          </div>
          <button className="cyber-btn-icon" onClick={onClose}>
            <X size={18} />
          </button>
        </div>

        {/* Navigation Tabs */}
        <div className="guide-nav-tabs">
          <button
            className={`guide-tab ${activeCategory === 'buttons' ? 'active' : ''}`}
            onClick={() => setActiveCategory('buttons')}
          >
            <Activity size={15} /> Action Buttons
          </button>
          <button
            className={`guide-tab ${activeCategory === 'graphs' ? 'active' : ''}`}
            onClick={() => setActiveCategory('graphs')}
          >
            <Waves size={15} /> Graphs & 3D Topography
          </button>
          <button
            className={`guide-tab ${activeCategory === 'models' ? 'active' : ''}`}
            onClick={() => setActiveCategory('models')}
          >
            <Layers size={15} /> Neural Architectures
          </button>
          <button
            className={`guide-tab ${activeCategory === 'verdicts' ? 'active' : ''}`}
            onClick={() => setActiveCategory('verdicts')}
          >
            <ShieldCheck size={15} /> Verdicts & Thresholds
          </button>
        </div>

        {/* Content Body */}
        <div className="modal-body-scrollable">
          {/* 1. Action Buttons */}
          {activeCategory === 'buttons' && (
            <div className="guide-section">
              <h3 className="guide-subtitle">EVERY BUTTON EXPLAINED</h3>
              <div className="guide-grid">
                <div className="guide-item">
                  <div className="guide-item-header">
                    <span className="guide-chip cyan">INSPECT BITSTREAM</span>
                    <span className="cyber-mono text-xs text-muted">Passive Verification</span>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    <strong>What it does:</strong> Computes the cryptographic SHA-256 integrity hash, verifies file container headers, audio sample rates, video frame counts, and duration <em>without executing neural model inference</em>.
                  </p>
                  <p className="text-xs text-cyan mt-1">
                    <strong>Value:</strong> Guarantees chain of custody and proves whether the file was altered before neural scanning.
                  </p>
                </div>

                <div className="guide-item">
                  <div className="guide-item-header">
                    <span className="guide-chip magenta">ANALYZE MODALITY</span>
                    <span className="cyber-mono text-xs text-muted">Deep Neural Scan</span>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    <strong>What it does:</strong> Feeds the media stream into the active deep learning detector (Spatial CNN + 2D FFT, Temporal BiLSTM, or Dual-Domain Audio Ensemble) to calculate fake/real probability distributions.
                  </p>
                  <p className="text-xs text-cyan mt-1">
                    <strong>Value:</strong> Produces actionable deepfake risk scores, Grad-CAM heatmaps, and acoustic telemetry.
                  </p>
                </div>

                <div className="guide-item">
                  <div className="guide-item-header">
                    <span className="guide-chip purple">MODEL TELEMETRY</span>
                    <span className="cyber-mono text-xs text-muted">Architecture Inspector</span>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    <strong>What it does:</strong> Opens the technical inspector showing loaded weights paths, parameter counts, input tensor dimensions, and calibrated decision boundaries for all four modalities.
                  </p>
                </div>

                <div className="guide-item">
                  <div className="guide-item-header">
                    <span className="guide-chip lime">EXPORT DOSSIER</span>
                    <span className="cyber-mono text-xs text-muted">Cryptographic Proof</span>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    <strong>What it does:</strong> Serializes the complete inspection results, timestamp, SHA-256 digest, raw logits, and modality breakdown into a downloadable JSON audit certificate.
                  </p>
                </div>

                <div className="guide-item">
                  <div className="guide-item-header">
                    <span className="guide-chip cyan">QUICK-LOAD SAMPLES</span>
                    <span className="cyber-mono text-xs text-muted">1-Click Demonstrator</span>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    <strong>What it does:</strong> Instantly fetches curated benchmark media (Authentic Human Face, GenAI Diffusion Face, Authentic Voice, Synthesized Voice Clone, Deepfake Video) directly from storage into the workspace.
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* 2. Graphs & 3D Topography */}
          {activeCategory === 'graphs' && (
            <div className="guide-section">
              <h3 className="guide-subtitle">EVERY GRAPH & 3D VISUALIZATION EXPLAINED</h3>
              <div className="guide-grid">
                <div className="guide-item full-width">
                  <div className="guide-item-header">
                    <span className="guide-chip cyan">3D ACOUSTIC TOPOGRAPHY SURFACE</span>
                    <span className="cyber-mono text-xs text-muted">Time · Frequency · Amplitude</span>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    <strong>What it visualizes:</strong> An interactive 3-dimensional physical landscape of sound:
                  </p>
                  <ul className="text-xs text-muted mt-1 space-y-1 list-disc list-inside">
                    <li><strong className="text-white">X-Axis (Width):</strong> Time domain progression across the utterance (seconds).</li>
                    <li><strong className="text-white">Z-Axis (Depth):</strong> 64 Mel-frequency filterbanks spanning from 0 Hz (bass) to 8,000 Hz (treble).</li>
                    <li><strong className="text-white">Y-Axis (Height & Color):</strong> Log-spectral energy amplitude in decibels (dB), from dark indigo (silent floor) to neon green (peak harmonic resonance).</li>
                  </ul>
                  <div className="spec-callout mt-2">
                    <strong className="text-lime text-xs">How to Spot an AI Voice Clone:</strong>
                    <p className="text-xs text-muted mt-1">
                      Authentic human vocal tracts produce rich, organic harmonic overtones extending smoothly beyond 4 kHz. Neural vocoders (HiFi-GAN, WaveGlow, ElevenLabs) leave a sharp artificial energy drop-off above 4 kHz, phase voids, and rigid, robotic harmonic ridges visible on this surface.
                    </p>
                  </div>
                </div>

                <div className="guide-item">
                  <div className="guide-item-header">
                    <span className="guide-chip magenta">2D MEL-SPECTROGRAM HEATMAP</span>
                    <span className="cyber-mono text-xs text-muted">Frequency Distribution</span>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    <strong>What it does:</strong> Displays the normalized Log-Mel spectrogram fed into AudioSpoofCNN. Color intensity tracks acoustic energy density across time steps.
                  </p>
                </div>

                <div className="guide-item">
                  <div className="guide-item-header">
                    <span className="guide-chip lime">2D FFT AZIMUTHAL POWER SPECTRUM</span>
                    <span className="cyber-mono text-xs text-muted">Frequency Domain GenAI Flag</span>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    <strong>What it does:</strong> Performs Fast Fourier Transform on pixel matrices. Natural camera photographs follow a smooth 1/f power-law decay. Diffusion models (Midjourney, DALL-E) introduce high-frequency periodic lattice spikes.
                  </p>
                </div>

                <div className="guide-item">
                  <div className="guide-item-header">
                    <span className="guide-chip purple">TEMPORAL BiLSTM SEQUENCE CURVE</span>
                    <span className="cyber-mono text-xs text-muted">16-Frame Stability</span>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    <strong>What it does:</strong> Tracks inter-frame feature variance over 16 video frames. FaceSwap and DeepFaceLab leave sudden frame-to-frame boundary jitter and flickering.
                  </p>
                </div>

                <div className="guide-item">
                  <div className="guide-item-header">
                    <span className="guide-chip cyan">MULTIMODAL RADAR TELEMETRY</span>
                    <span className="cyber-mono text-xs text-muted">5-Axis Risk Polygon</span>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    <strong>What it does:</strong> Plots confidence across Spatial, Frequency, Temporal, Acoustic, and Biological dimensions. A collapsed polygon signals authentic media; an expanded polygon reveals manipulation.
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* 3. Neural Architectures */}
          {activeCategory === 'models' && (
            <div className="guide-section">
              <h3 className="guide-subtitle">MULTIMODAL NEURAL ARCHITECTURES</h3>
              <div className="guide-grid">
                <div className="guide-item">
                  <strong className="text-white text-xs">1. Spatial Image Forensics (EfficientNet-B0 + 2D FFT)</strong>
                  <p className="text-xs text-muted mt-1">
                    Identifies boundary blending seams, eye distortion, and GAN pixel grids. Dual-domain FFT detects full-frame generative AI synthesis.
                  </p>
                </div>
                <div className="guide-item">
                  <strong className="text-white text-xs">2. Temporal Video Forensics (BiLSTM 16-Frame)</strong>
                  <p className="text-xs text-muted mt-1">
                    Margin-expanded (+25%) face cropper standardizes 224x224 crops. Bidirectional LSTM analyzes temporal coherence across consecutive frames.
                  </p>
                </div>
                <div className="guide-item">
                  <strong className="text-white text-xs">3. Acoustic Ensemble (AudioSpoofCNN + Wav2Vec 2.0 Base)</strong>
                  <p className="text-xs text-muted mt-1">
                    Hybrid combination: 64-band Log-Mel CNN captures frequency artifacts, while 94.3M-parameter Wav2Vec 2.0 transformer analyzes raw waveforms for vocoder stillness and phoneme transitions.
                  </p>
                </div>
                <div className="guide-item">
                  <strong className="text-white text-xs">4. Dynamic Multimodal Late Fusion</strong>
                  <p className="text-xs text-muted mt-1">
                    Bayesian confidence fusion dynamically adjusts weights when modalities are missing (e.g. silent video automatically re-normalizes weights to visual + temporal).
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* 4. Verdicts & Thresholds */}
          {activeCategory === 'verdicts' && (
            <div className="guide-section">
              <h3 className="guide-subtitle">DECISION BOUNDARIES & LEGAL COMPLIANCE</h3>
              <div className="guide-grid">
                <div className="guide-item">
                  <div className="flex items-center gap-2">
                    <span className="status-dot dot-active" />
                    <strong className="text-lime text-xs">REAL-LIKE (Low Risk)</strong>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    Spoof probability is below the calibrated decision threshold. No pervasive deepfake manipulation artifacts were detected across tested domains.
                  </p>
                </div>

                <div className="guide-item">
                  <div className="flex items-center gap-2">
                    <span className="status-dot dot-offline" />
                    <strong className="text-magenta text-xs">SPOOF-LIKE (High Risk)</strong>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    Spoof probability exceeds the decision threshold. Significant synthetic generation or manipulation artifacts were flagged.
                  </p>
                </div>

                <div className="guide-item">
                  <div className="flex items-center gap-2">
                    <span className="status-dot" style={{ background: '#ffaa00' }} />
                    <strong className="text-yellow text-xs">INCONCLUSIVE (Moderate Risk)</strong>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    Score falls within a narrow confidence margin (+/- 2%) around the decision threshold. Requires secondary human forensic inspection.
                  </p>
                </div>

                <div className="guide-item">
                  <strong className="text-cyan text-xs">Threshold Calibration</strong>
                  <p className="text-xs text-muted mt-1">
                    Decision thresholds are empirically calibrated on evaluation benchmark development sets to minimize Equal Error Rate (EER) and prevent false accusations.
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
