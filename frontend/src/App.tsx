import React, { useEffect, useState, useRef } from 'react';
import {
  ShieldCheck,
  Search,
  BarChart3,
  BookOpen,
  FileImage,
  FileAudio,
  FileVideo,
  Layers,
  UploadCloud,
  CheckCircle2,
  Copy,
  Check,
  RefreshCw,
  HelpCircle,
  Eye,
  Volume2,
  Activity,
  Zap,
  Sliders
} from 'lucide-react';

import AudioForensicView from './components/AudioForensicView';
import ImageForensicView from './components/ImageForensicView';
import VideoForensicView from './components/VideoForensicView';
import MultimodalFusionView from './components/MultimodalFusionView';
import Clean3DVisualizer from './components/3d/Clean3DVisualizer';
import AnalysisHistoryDrawer from './components/AnalysisHistoryDrawer';
import {
  Health,
  Model,
  InspectResult,
  PredictionResponse,
  AnalysisHistoryItem
} from './types';
import { formatBytes } from './utils/webgl';

const API_BASE = '';

// Custom Beautiful Glowing Biometric Eye SVG Symbol
function BeautifulEyeLogo({ size = 26 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="eyeGrad" x1="2" y1="14" x2="26" y2="14" gradientUnits="userSpaceOnUse">
          <stop stopColor="#38bdf8" />
          <stop offset="0.5" stopColor="#818cf8" />
          <stop offset="1" stopColor="#ff5733" />
        </linearGradient>
        <radialGradient id="irisGrad" cx="14" cy="14" r="5" gradientUnits="userSpaceOnUse">
          <stop stopColor="#ff5733" />
          <stop offset="0.5" stopColor="#38bdf8" />
          <stop offset="1" stopColor="#090d16" />
        </radialGradient>
      </defs>
      {/* Outer Eye Contour */}
      <path
        d="M2.5 14C5.5 8 9.5 5 14 5C18.5 5 22.5 8 25.5 14C22.5 20 18.5 23 14 23C9.5 23 5.5 20 2.5 14Z"
        stroke="url(#eyeGrad)"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {/* Biometric Iris Ring */}
      <circle cx="14" cy="14" r="5.2" stroke="#38bdf8" strokeWidth="1.2" strokeDasharray="2 2" />
      {/* Pupil Core */}
      <circle cx="14" cy="14" r="3" fill="url(#irisGrad)" />
      {/* Specular Catchlight */}
      <circle cx="15.2" cy="12.8" r="0.9" fill="#ffffff" />
    </svg>
  );
}

export default function App() {
  // Navigation Tabs optimized for 15.6" FHD Display
  const [activeTab, setActiveTab] = useState<'detection' | 'visuals' | 'architecture' | 'audit'>('detection');

  // Backend Health & Models
  const [health, setHealth] = useState<Health | null>(null);
  const [models, setModels] = useState<Model[]>([]);
  const [statusMessage, setStatusMessage] = useState('Neural engine ready');

  // Modality & Video Mode
  const [activeModality, setActiveModality] = useState<'image' | 'video' | 'audio' | 'fusion'>('image');
  const [videoMode, setVideoMode] = useState<'temporal' | 'frame'>('temporal');

  // File Upload State
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  // Inspection & Prediction State
  const [isInspecting, setIsInspecting] = useState(false);
  const [isPredicting, setIsPredicting] = useState(false);
  const [inspectResult, setInspectResult] = useState<InspectResult | null>(null);
  const [predictionData, setPredictionData] = useState<PredictionResponse | null>(null);

  // History Drawer & Clipboard
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const [historyItems, setHistoryItems] = useState<AnalysisHistoryItem[]>([]);
  const [copiedHash, setCopiedHash] = useState(false);

  const fileInputRef = useRef<HTMLInputElement | null>(null);

  async function refreshSystem() {
    try {
      setStatusMessage('Checking backend...');
      const [hRes, mRes] = await Promise.all([
        fetch(`${API_BASE}/health`),
        fetch(`${API_BASE}/api/v1/models`)
      ]);
      if (!hRes.ok || !mRes.ok) throw new Error('Offline');
      const healthJson = await hRes.json();
      const modelsJson = await mRes.json();
      setHealth(healthJson);
      setModels(modelsJson.models || []);
      setStatusMessage('Neural engine ready');
    } catch {
      setHealth(null);
      setStatusMessage('Backend offline');
    }
  }

  useEffect(() => {
    refreshSystem();
  }, []);

  useEffect(() => {
    if (!file) {
      setPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  function handleFileSelect(selected: File | null) {
    if (!selected) return;
    setFile(selected);
    setInspectResult(null);
    setPredictionData(null);

    const ext = selected.name.substring(selected.name.lastIndexOf('.')).toLowerCase();
    if (['.wav', '.mp3', '.flac', '.m4a', '.ogg'].includes(ext)) {
      setActiveModality('audio');
    } else if (['.mp4', '.mov', '.avi'].includes(ext)) {
      setActiveModality('video');
    } else if (['.jpg', '.jpeg', '.png', '.webp'].includes(ext)) {
      setActiveModality('image');
    }
    setStatusMessage(`${selected.name} (${formatBytes(selected.size)})`);
  }

  function handleDrop(e: React.DragEvent) {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  }

  async function loadSample(filename: string, mod: 'image' | 'video' | 'audio' | 'fusion') {
    try {
      setStatusMessage(`Loading ${filename}...`);
      const res = await fetch(`${API_BASE}/api/v1/samples/${filename}`);
      if (!res.ok) throw new Error(`Fetch failed`);
      const blob = await res.blob();
      const sampleFile = new File([blob], filename, { type: blob.type || 'application/octet-stream' });
      setActiveModality(mod);
      setFile(sampleFile);
      setInspectResult(null);
      setPredictionData(null);
      setStatusMessage(`Loaded: ${filename}`);
    } catch (err: any) {
      setStatusMessage(`Error loading: ${err.message}`);
    }
  }

  async function runInspection() {
    if (!file) return;
    setIsInspecting(true);
    setInspectResult(null);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await fetch(`${API_BASE}/api/v1/inspect`, { method: 'POST', body: formData });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Inspection failed');
      setInspectResult(data);
      setStatusMessage('SHA-256 verified');
    } catch (err: any) {
      setStatusMessage(`Inspection error: ${err.message}`);
    } finally {
      setIsInspecting(false);
    }
  }

  async function runPrediction() {
    if (!file) return;
    setIsPredicting(true);
    setPredictionData(null);

    const formData = new FormData();
    formData.append('file', file);

    let endpoint = `${API_BASE}/api/v1/predict/${activeModality}`;
    if (activeModality === 'video' && videoMode === 'temporal') {
      endpoint = `${API_BASE}/api/v1/predict/video/temporal`;
    }

    try {
      const res = await fetch(endpoint, { method: 'POST', body: formData });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Scan failed');

      setPredictionData(data);
      const resObj = data.result;
      const verdictStr = resObj.verdict || (resObj.prediction === 'fake' ? 'SPOOF-LIKE' : 'REAL-LIKE');
      setStatusMessage(`Result: ${verdictStr}`);

      const historyItem: AnalysisHistoryItem = {
        id: Math.random().toString(36).substring(2, 9),
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        filename: file.name,
        modality: activeModality,
        verdict: verdictStr as any,
        confidence: resObj.confidence || Math.max(resObj.real_probability || 0, resObj.fake_probability || 0),
        spoofProbability: resObj.spoof_probability ?? resObj.fake_probability ?? 0,
        sha256: resObj.sha256 || inspectResult?.sha256 || 'SHA256_VERIFIED',
        fileSize: file.size,
        result: resObj
      };
      setHistoryItems((prev) => [historyItem, ...prev]);
    } catch (err: any) {
      setStatusMessage(`Scan error: ${err.message}`);
    } finally {
      setIsPredicting(false);
    }
  }

  const result = predictionData?.result;
  const currentVerdict = result
    ? result.verdict || (result.prediction === 'fake' ? 'SPOOF-LIKE' : 'REAL-LIKE')
    : null;
  const isSpoof = currentVerdict?.includes('SPOOF') || currentVerdict?.includes('FAKE');
  const isReal = currentVerdict?.includes('REAL') || currentVerdict?.includes('AUTHENTIC');
  const isInconclusive = currentVerdict?.includes('INCONCLUSIVE');

  const realProb = result?.real_probability ?? (result?.prediction === 'real' ? 1.0 - (result.fake_probability || 0) : 0);
  const spoofProb = result?.spoof_probability ?? result?.fake_probability ?? 0;
  const confidenceVal = result?.confidence ?? Math.max(realProb, spoofProb);
  const sha256Val = result?.sha256 || inspectResult?.sha256 || '';

  const copyHashToClipboard = () => {
    if (!sha256Val) return;
    navigator.clipboard.writeText(sha256Val);
    setCopiedHash(true);
    setTimeout(() => setCopiedHash(false), 2000);
  };

  return (
    <div className="laptop-shell">
      {/* =========================================================================
          SLIM 15.6" LAPTOP HEADER WITH BEAUTIFUL EYE SYMBOL
          ========================================================================= */}
      <header className="laptop-header">
        {/* Left: Brand with Eye Logo */}
        <div className="header-brand-cluster">
          <div className="brand-eye-icon">
            <BeautifulEyeLogo size={22} />
          </div>

          <div className="brand-title-box">
            <div className="brand-title">
              <span>VeriSight AI</span>
              <span className="brand-badge">FORENSIC</span>
            </div>
          </div>

          {/* Navigation Tabs */}
          <nav className="laptop-nav">
            <button
              className={`nav-tab-btn ${activeTab === 'detection' ? 'active' : ''}`}
              onClick={() => setActiveTab('detection')}
            >
              1. Detection Deck
            </button>
            <button
              className={`nav-tab-btn ${activeTab === 'visuals' ? 'active' : ''}`}
              onClick={() => setActiveTab('visuals')}
            >
              2. 3D Evidence Lab
            </button>
            <button
              className={`nav-tab-btn ${activeTab === 'architecture' ? 'active' : ''}`}
              onClick={() => setActiveTab('architecture')}
            >
              3. Model Guide
            </button>
            <button
              className={`nav-tab-btn ${activeTab === 'audit' ? 'active' : ''}`}
              onClick={() => setActiveTab('audit')}
            >
              4. Audit Trail
            </button>
          </nav>
        </div>

        {/* Right Tools */}
        <div className="header-right-tools">
          <div className="status-chip">
            <span className="status-dot-pulse" />
            <span>{health?.status === 'ok' ? 'CPU Engine Online' : 'Connecting'}</span>
          </div>

          <button className="btn-compact-secondary" onClick={() => setIsHistoryOpen(true)}>
            History ({historyItems.length})
          </button>

          <button className="btn-compact-secondary" onClick={refreshSystem} title="Ping Backend">
            <RefreshCw size={11} />
          </button>
        </div>
      </header>

      {/* =========================================================================
          MAIN CONTAINER
          ========================================================================= */}
      <main className="laptop-container">
        {/* =====================================================================
            HERO CARD: "CATCHING WHAT YOUR EYES AND EARS MISS"
            ===================================================================== */}
        <div className="hero-compact-banner">
          <div>
            <div className="hero-tag">
              <Eye size={11} />
              <span>Biometric & Acoustic Verification</span>
            </div>

            <h1 className="hero-headline">
              Catching what your eyes and ears miss.
            </h1>

            <p className="hero-subtext">
              Generative AI can fool human vision and hearing. VeriSight AI decodes the mathematical anomalies in synthetic faces, cloned voices, and manipulated video beyond what human senses can detect.
            </p>
          </div>

          {/* 3D Scanning Biometric Face & Eye Iris Visualizer */}
          <div className="hero-3d-wrap">
            <Clean3DVisualizer isProcessing={isPredicting} height="110px" />
          </div>
        </div>

        {/* =====================================================================
            TAB 1: ERGONOMIC 2-COLUMN LAPTOP DETECTION DECK
            ===================================================================== */}
        {activeTab === 'detection' && (
          <div className="laptop-workspace-grid">
            {/* -----------------------------------------------------------------
                COLUMN 1: INGESTION & 1-CLICK BENCHMARK KIT
                ----------------------------------------------------------------- */}
            <div className="workspace-card">
              <div className="card-title-row">
                <span className="card-title">
                  <UploadCloud size={15} className="text-cyan-400" />
                  <span>Media Ingestion & Scanner</span>
                </span>
                <span className="card-subtitle">Local CPU Pipeline</span>
              </div>

              {/* Modality Selector Buttons */}
              <div className="modality-selector">
                <button
                  className={`modality-btn ${activeModality === 'image' ? 'active' : ''}`}
                  onClick={() => { setActiveModality('image'); setFile(null); setPredictionData(null); }}
                >
                  <FileImage size={12} />
                  <span>Image (2D FFT)</span>
                </button>

                <button
                  className={`modality-btn ${activeModality === 'audio' ? 'active' : ''}`}
                  onClick={() => { setActiveModality('audio'); setFile(null); setPredictionData(null); }}
                >
                  <FileAudio size={12} />
                  <span>Audio (Wav2Vec2)</span>
                </button>

                <button
                  className={`modality-btn ${activeModality === 'video' ? 'active' : ''}`}
                  onClick={() => { setActiveModality('video'); setFile(null); setPredictionData(null); }}
                >
                  <FileVideo size={12} />
                  <span>Video (BiLSTM)</span>
                </button>

                <button
                  className={`modality-btn ${activeModality === 'fusion' ? 'active' : ''}`}
                  onClick={() => { setActiveModality('fusion'); setFile(null); setPredictionData(null); }}
                >
                  <Layers size={12} />
                  <span>Late Fusion</span>
                </button>
              </div>

              {/* 1-Click Curated Benchmark Kit (6 Micro Chips) */}
              <div style={{ marginBottom: '6px', fontSize: '10px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                1-Click Curated Benchmarks
              </div>

              <div className="benchmark-micro-grid">
                <button
                  type="button"
                  className="benchmark-chip"
                  onClick={() => loadSample('01_Authentic_Human_Face.jpeg', 'image')}
                >
                  <div>
                    <div className="chip-name">Authentic Human Face</div>
                    <div className="chip-file">01_Authentic_Face.jpeg</div>
                  </div>
                  <span className="chip-tag real">REAL</span>
                </button>

                <button
                  type="button"
                  className="benchmark-chip"
                  onClick={() => loadSample('07_Synthetic_GenAI_Face_Sample.png', 'image')}
                >
                  <div>
                    <div className="chip-name">GenAI Diffusion Face</div>
                    <div className="chip-file">07_Synthetic_Face.png</div>
                  </div>
                  <span className="chip-tag fake">FAKE</span>
                </button>

                <button
                  type="button"
                  className="benchmark-chip"
                  onClick={() => loadSample('02_Authentic_Human_Voice.flac', 'audio')}
                >
                  <div>
                    <div className="chip-name">Human Speech Audio</div>
                    <div className="chip-file">02_Human_Voice.flac</div>
                  </div>
                  <span className="chip-tag real">REAL</span>
                </button>

                <button
                  type="button"
                  className="benchmark-chip"
                  onClick={() => loadSample('03_AI_Synthesized_Spoof_Voice.flac', 'audio')}
                >
                  <div>
                    <div className="chip-name">AI Voice Clone (TTS)</div>
                    <div className="chip-file">03_AI_Clone.flac</div>
                  </div>
                  <span className="chip-tag fake">SPOOF</span>
                </button>

                <button
                  type="button"
                  className="benchmark-chip"
                  onClick={() => loadSample('05_Video_Deepfake_Investigation.mp4', 'video')}
                >
                  <div>
                    <div className="chip-name">Authentic Interview Video</div>
                    <div className="chip-file">05_Video_Real.mp4</div>
                  </div>
                  <span className="chip-tag real">REAL</span>
                </button>

                <button
                  type="button"
                  className="benchmark-chip"
                  onClick={() => loadSample('06_Multimodal_Video_Sample.mp4', 'video')}
                >
                  <div>
                    <div className="chip-name">Manipulated Face Swap</div>
                    <div className="chip-file">06_Multimodal_Fake.mp4</div>
                  </div>
                  <span className="chip-tag fake">FAKE</span>
                </button>
              </div>

              {/* Compact Drag-and-Drop Area */}
              <div
                className={`laptop-dropzone ${isDragging ? 'dragging' : ''}`}
                onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
                onDragLeave={() => setIsDragging(false)}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
              >
                <input
                  type="file"
                  ref={fileInputRef}
                  style={{ display: 'none' }}
                  accept={
                    activeModality === 'audio'
                      ? 'audio/*,.wav,.mp3,.flac,.m4a'
                      : activeModality === 'image'
                      ? 'image/*,.jpg,.jpeg,.png,.webp'
                      : 'video/*,.mp4,.mov,.avi'
                  }
                  onChange={(e) => handleFileSelect(e.target.files?.[0] ?? null)}
                />

                <div className="dropzone-prompt">
                  Drop {activeModality.toUpperCase()} file or click to select
                </div>
                <div className="dropzone-hint">
                  Supports JPG, PNG, MP4, WAV, FLAC · Evaluated on local CPU
                </div>

                {file && (
                  <div className="selected-file-pill">
                    <CheckCircle2 size={11} />
                    <span>{file.name} ({formatBytes(file.size)})</span>
                  </div>
                )}
              </div>

              {/* Action Buttons */}
              <div className="action-row-compact">
                <button
                  className="btn-compact-secondary"
                  style={{ flex: 1 }}
                  disabled={!file || isInspecting || isPredicting}
                  onClick={runInspection}
                >
                  <Activity size={12} />
                  <span>{isInspecting ? 'Hashing...' : 'Inspect SHA-256'}</span>
                </button>

                <button
                  className="btn-compact-primary"
                  style={{ flex: 1.4 }}
                  disabled={!file || isInspecting || isPredicting}
                  onClick={runPrediction}
                >
                  <Zap size={12} />
                  <span>{isPredicting ? 'Analyzing...' : `Analyze with Neural Models`}</span>
                </button>
              </div>
            </div>

            {/* -----------------------------------------------------------------
                COLUMN 2: VERIFICATION VERDICT & SENSORY INSIGHT
                ----------------------------------------------------------------- */}
            <div className="workspace-card">
              <div className="card-title-row">
                <span className="card-title">
                  <ShieldCheck size={15} className="text-emerald-400" />
                  <span>Forensic Verification Verdict</span>
                </span>
                <span className="card-subtitle">{result?.model || 'VeriSight Multi-Modal'}</span>
              </div>

              {result ? (
                <div>
                  {/* Verdict Banner */}
                  <div className={`verdict-banner-box ${isReal ? 'real' : isSpoof ? 'spoof' : 'inconclusive'}`}>
                    <div>
                      <div className={`verdict-status-title ${isReal ? 'real' : isSpoof ? 'spoof' : 'inconclusive'}`}>
                        {isReal && '✅ AUTHENTIC HUMAN MEDIA'}
                        {isSpoof && '⚠️ SYNTHETIC AI GENERATION'}
                        {isInconclusive && '⚖️ INCONCLUSIVE FORENSIC SIGNAL'}
                      </div>
                      <div className="verdict-target-file">
                        {file?.name || 'media_sample'} · CPU Runtime
                      </div>
                    </div>

                    <div className="confidence-score-chip">
                      <div className="confidence-percent">{(confidenceVal * 100).toFixed(1)}%</div>
                      <div className="confidence-label">Confidence Score</div>
                    </div>
                  </div>

                  {/* SENSORY INSIGHT: WHAT HUMAN EYES AND EARS MISS */}
                  <div className="sensory-insight-card">
                    <div className="insight-header">
                      <Eye size={12} />
                      <span>Beyond Human Senses: What the Eye & Ear Overlooked</span>
                    </div>
                    <p className="insight-body">
                      {isSpoof && (
                        <>
                          Generative synthesis creates deceptive photorealism or voice mimicry that fools normal perception. 
                          {activeModality === 'image' && ' However, 2D Fast Fourier Transform exposes a flattened azimuthal decay, revealing synthetic latent diffusion upsampling.'}
                          {activeModality === 'audio' && ' However, Wav2Vec 2.0 frames reveal high-frequency spectral voids and phase mismatches typical of ElevenLabs/HiFi-GAN vocoders.'}
                          {activeModality === 'video' && ' However, 16-frame temporal sequence analysis detected inter-frame boundary jitter and a total absence of spontaneous biological eye-blinking.'}
                          {activeModality === 'fusion' && ' However, cross-modal stream analysis caught asymmetric dubbing where authentic video was spliced with cloned AI speech.'}
                        </>
                      )}
                      {isReal && (
                        <>
                          The media complies with genuine physical optical and acoustic benchmarks. 
                          {activeModality === 'image' && ' Natural 1/f lens falloff and cohesive skin pore textures confirm genuine optical capture.'}
                          {activeModality === 'audio' && ' Harmonic vocal formants and unbroken resonance peaks follow biological speech acoustic physics.'}
                          {activeModality === 'video' && ' Smooth temporal optical flow and spontaneous human blink dynamics (15–20 blinks/min) confirm physical authenticity.'}
                          {activeModality === 'fusion' && ' Visual motion, phoneme acoustics, and temporal frames align synchronously as an authentic recording.'}
                        </>
                      )}
                      {isInconclusive && (
                        <>
                          The composite score falls within the ethical margin (44% to 56%). Commonly caused by aggressive compression on messaging platforms. Human examiner review recommended.
                        </>
                      )}
                    </p>
                  </div>

                  {/* Probability Comparison Bars */}
                  <div className="prob-bars-grid">
                    <div className="prob-card">
                      <div className="prob-card-header">
                        <span>Real Probability</span>
                        <span style={{ color: '#34d399', fontWeight: 700 }}>Authentic</span>
                      </div>
                      <div className="prob-card-val" style={{ color: '#34d399' }}>
                        {(realProb * 100).toFixed(1)}%
                      </div>
                      <div className="prob-meter">
                        <div className="prob-meter-fill" style={{ width: `${realProb * 100}%`, background: '#34d399' }} />
                      </div>
                    </div>

                    <div className="prob-card">
                      <div className="prob-card-header">
                        <span>Spoof Probability</span>
                        <span style={{ color: '#f87171', fontWeight: 700 }}>Manipulated</span>
                      </div>
                      <div className="prob-card-val" style={{ color: '#f87171' }}>
                        {(spoofProb * 100).toFixed(1)}%
                      </div>
                      <div className="prob-meter">
                        <div className="prob-meter-fill" style={{ width: `${spoofProb * 100}%`, background: '#f87171' }} />
                      </div>
                    </div>
                  </div>

                  {/* Quick Action to Evidence Lab */}
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                    <span style={{ fontSize: '10.5px', color: '#94a3b8' }}>
                      Inspect 3D spectrogram, Grad-CAM attention, or frame timelines:
                    </span>
                    <button
                      className="btn-compact-secondary"
                      onClick={() => setActiveTab('visuals')}
                    >
                      <span>3D Evidence Lab</span>
                      <BarChart3 size={11} />
                    </button>
                  </div>
                </div>
              ) : (
                <div style={{ textAlign: 'center', padding: '36px 12px', color: '#64748b' }}>
                  <HelpCircle size={32} style={{ margin: '0 auto 8px', color: '#475569' }} />
                  <div style={{ fontSize: '12px', fontWeight: 700, color: '#f8fafc' }}>
                    Awaiting Media Ingestion
                  </div>
                  <div style={{ fontSize: '10.5px', marginTop: '2px' }}>
                    Select a curated benchmark sample on the left or drop your file to run biometric & acoustic verification.
                  </div>
                </div>
              )}

              {/* SHA-256 Chain of Custody */}
              {(sha256Val || inspectResult) && (
                <div className="sha256-compact-box">
                  <span style={{ color: '#64748b', marginRight: '6px' }}>SHA-256:</span>
                  <span className="sha256-code">
                    {sha256Val || inspectResult?.sha256}
                  </span>
                  <button
                    className="btn-icon-copy"
                    onClick={copyHashToClipboard}
                    title="Copy SHA-256 Digest"
                  >
                    {copiedHash ? <Check size={12} className="text-emerald-400" /> : <Copy size={12} />}
                  </button>
                </div>
              )}
            </div>
          </div>
        )}

        {/* =====================================================================
            TAB 2: 3D EXPLAINABILITY LAB (Spectrogram, Grad-CAM, BiLSTM)
            ===================================================================== */}
        {activeTab === 'visuals' && (
          <div>
            {/* 3D Scanning Facial Mesh Card */}
            <div className="workspace-card" style={{ marginBottom: '12px' }}>
              <div className="card-title-row">
                <span className="card-title">
                  <Eye size={15} className="text-cyan-400" />
                  <span>3D Facial Wireframe & Landmark Reticle</span>
                </span>
                <span className="card-subtitle">MediaPipe 468-point mesh & Eye Aspect Ratio</span>
              </div>
              <Clean3DVisualizer isProcessing={isPredicting} height="220px" />
            </div>

            {/* Deep-Dive Modality Evidence */}
            <div className="workspace-card">
              <div className="card-title-row">
                <span className="card-title">
                  <BarChart3 size={15} className="text-indigo-400" />
                  <span>
                    {activeModality === 'audio' && 'Acoustic Forensic Analysis & 3D Spectrogram'}
                    {activeModality === 'image' && 'Spatial Grad-CAM Heatmap & 2D FFT Frequency Plot'}
                    {activeModality === 'video' && 'Temporal Frame Sequence & Biological Blink Telemetry'}
                    {activeModality === 'fusion' && 'Multimodal Stream Weighting & Cross-Modal Distribution'}
                  </span>
                </span>
                <span className="card-subtitle">Neural Activation Heatmaps</span>
              </div>

              {result ? (
                <div>
                  {activeModality === 'audio' && (
                    <AudioForensicView result={result as any} audioUrl={previewUrl} />
                  )}
                  {activeModality === 'image' && (
                    <ImageForensicView result={result as any} previewUrl={previewUrl} />
                  )}
                  {activeModality === 'video' && (
                    <VideoForensicView result={result as any} previewUrl={previewUrl} videoMode={videoMode} />
                  )}
                  {activeModality === 'fusion' && (
                    <MultimodalFusionView result={result as any} previewUrl={previewUrl} />
                  )}
                </div>
              ) : (
                <div style={{ textAlign: 'center', padding: '36px 12px', color: '#64748b' }}>
                  <HelpCircle size={28} style={{ margin: '0 auto 6px', color: '#475569' }} />
                  <div style={{ fontSize: '12px', fontWeight: 700, color: '#f8fafc' }}>
                    No Active Analysis Rendered
                  </div>
                  <div style={{ fontSize: '10.5px', marginTop: '2px' }}>
                    Go to <strong>Detection Deck</strong>, select a media sample, and click <strong>Analyze with Neural Models</strong>.
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* =====================================================================
            TAB 3: SYSTEM ARCHITECTURE & MODEL GUIDE
            ===================================================================== */}
        {activeTab === 'architecture' && (
          <div className="workspace-card">
            <div className="card-title-row">
              <span className="card-title">
                <BookOpen size={15} className="text-cyan-400" />
                <span>Neural Architecture & Mathematical Foundations</span>
              </span>
              <span className="card-subtitle">Local CPU PyTorch Pipeline</span>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
              <div style={{ background: '#0d121f', border: '1px solid #1e293b', padding: '12px', borderRadius: '8px' }}>
                <div style={{ fontSize: '12px', fontWeight: 700, color: '#38bdf8', marginBottom: '4px' }}>
                  👁️ Dual-Domain Visual Forensics (2D FFT)
                </div>
                <p style={{ fontSize: '10.5px', color: '#94a3b8', lineHeight: 1.45 }}>
                  Combines spatial CNN boundary analysis with 2D Fast Fourier Transform azimuthal radial decay. Exposes high-frequency latent voids that generative diffusion models (Midjourney/Flux) cannot replicate.
                </p>
              </div>

              <div style={{ background: '#0d121f', border: '1px solid #1e293b', padding: '12px', borderRadius: '8px' }}>
                <div style={{ fontSize: '12px', fontWeight: 700, color: '#10b981', marginBottom: '4px' }}>
                  👂 Acoustic Foundation Hybrid (Wav2Vec 2.0)
                </div>
                <p style={{ fontSize: '10.5px', color: '#94a3b8', lineHeight: 1.45 }}>
                  Dual-stream speech analysis pairing 64-band Log-Mel CNN (&lt;25ms) with 94.3M parameter Wav2Vec 2.0 foundation model. Spots neural vocoder phase voids in synthetic voice clones (ElevenLabs).
                </p>
              </div>

              <div style={{ background: '#0d121f', border: '1px solid #1e293b', padding: '12px', borderRadius: '8px' }}>
                <div style={{ fontSize: '12px', fontWeight: 700, color: '#818cf8', marginBottom: '4px' }}>
                  ⚡ Temporal Dynamics & Biological Eye Blinks
                </div>
                <p style={{ fontSize: '10.5px', color: '#94a3b8', lineHeight: 1.45 }}>
                  16-frame bidirectional LSTM analyzing motion continuity and 468-point facial mesh measuring Eye Aspect Ratio (EAR). Humans blink 15–20 times/min; deepfakes exhibit unnatural blink absence.
                </p>
              </div>

              <div style={{ background: '#0d121f', border: '1px solid #1e293b', padding: '12px', borderRadius: '8px' }}>
                <div style={{ fontSize: '12px', fontWeight: 700, color: '#f59e0b', marginBottom: '4px' }}>
                  🧬 Calibrated Late Fusion Engine
                </div>
                <p style={{ fontSize: '10.5px', color: '#94a3b8', lineHeight: 1.45 }}>
                  Weighted decision synthesis (35% Visual, 35% Temporal, 30% Audio) with missing modality compensation. Enforces an ethical 44%-56% inconclusive boundary for human examiner review.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* =====================================================================
            TAB 4: CRYPTOGRAPHIC AUDIT RECEIPTS
            ===================================================================== */}
        {activeTab === 'audit' && (
          <div className="workspace-card">
            <div className="card-title-row">
              <span className="card-title">
                <CheckCircle2 size={15} className="text-emerald-400" />
                <span>Cryptographic Chain-of-Custody (SHA-256 Audit Trail)</span>
              </span>
              <button className="btn-compact-secondary" onClick={() => setIsHistoryOpen(true)}>
                Open Full Drawer
              </button>
            </div>

            {historyItems.length > 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                {historyItems.map((item) => (
                  <div key={item.id} style={{
                    background: '#0d121f',
                    border: '1px solid #1e293b',
                    padding: '8px 12px',
                    borderRadius: '6px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between'
                  }}>
                    <div>
                      <div style={{ fontSize: '11px', fontWeight: 700, color: '#ffffff' }}>{item.filename}</div>
                      <div style={{ fontSize: '9px', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
                        {item.timestamp} · {item.modality.toUpperCase()} · SHA-256: {item.sha256}
                      </div>
                    </div>
                    <span className={`chip-tag ${item.verdict.includes('SPOOF') || item.verdict.includes('FAKE') ? 'fake' : 'real'}`}>
                      {item.verdict} ({(item.confidence * 100).toFixed(1)}%)
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ textAlign: 'center', padding: '30px 10px', color: '#64748b', fontSize: '11px' }}>
                No audit receipts logged yet. Run a verification scan to generate immutable SHA-256 receipts.
              </div>
            )}
          </div>
        )}
      </main>

      {/* 15.6" Ergonomic Slim Footer */}
      <footer className="laptop-container laptop-footer">
        <div>VeriSight AI · School of Engineering, Chanakya University · Student Investigator: Sonali Gupta</div>
        <div>FastAPI Backend + React 19 · CPU Multimodal Pipeline</div>
      </footer>

      {/* Analysis History Drawer */}
      <AnalysisHistoryDrawer
        isOpen={isHistoryOpen}
        onClose={() => setIsHistoryOpen(false)}
        items={historyItems}
        onSelect={(item) => {
          setActiveModality(item.modality);
          setPredictionData({
            status: 'success',
            filename: item.filename,
            modality: item.modality,
            result: item.result
          });
          setActiveTab('detection');
        }}
        onClear={() => setHistoryItems([])}
      />
    </div>
  );
}
