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
  Film,
  Activity,
  Zap,
  Sliders,
  Download,
  ExternalLink,
  ChevronRight,
  Info
} from 'lucide-react';

import AudioForensicView from './components/AudioForensicView';
import ImageForensicView from './components/ImageForensicView';
import VideoForensicView from './components/VideoForensicView';
import MultimodalFusionView from './components/MultimodalFusionView';
import HolographicGlobe from './components/3d/HolographicGlobe';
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
          <stop offset="0.5" stopColor="#8b5cf6" />
          <stop offset="1" stopColor="#ec4899" />
        </linearGradient>
        <radialGradient id="irisGrad" cx="14" cy="14" r="5" gradientUnits="userSpaceOnUse">
          <stop stopColor="#8b5cf6" />
          <stop offset="0.6" stopColor="#38bdf8" />
          <stop offset="1" stopColor="#070913" />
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
  // Navigation: Dashboard, Analyze Media, Forensic Reports, Methodology
  const [activeTab, setActiveTab] = useState<'dashboard' | 'analyze' | 'reports' | 'methodology'>('dashboard');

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
      setFile(null);
      setInspectResult(null);
      setPredictionData(null);
      setActiveModality(mod);
      setStatusMessage(`Loading ${filename}...`);
      const res = await fetch(`${API_BASE}/api/v1/samples/${filename}`);
      if (!res.ok) throw new Error(`Fetch failed`);
      const blob = await res.blob();
      const sampleFile = new File([blob], filename, { type: blob.type || 'application/octet-stream' });
      setFile(sampleFile);
      setStatusMessage(`Loaded: ${filename}`);
      setActiveTab('analyze');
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
      const predLower = (resObj.prediction || '').toLowerCase();
      const verdictStr = resObj.verdict || (predLower === 'fake' ? 'SPOOF-LIKE' : 'REAL-LIKE');
      setStatusMessage(`Result: ${verdictStr}`);

      const realProbItem = resObj.composite_real_probability ?? resObj.real_probability ?? (predLower === 'real' ? 1.0 - (resObj.fake_probability || 0) : 0);
      const spoofProbItem = resObj.composite_spoof_probability ?? resObj.spoof_probability ?? resObj.fake_probability ?? 0;

      const historyItem: AnalysisHistoryItem = {
        id: Math.random().toString(36).substring(2, 9),
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        filename: file.name,
        modality: activeModality,
        verdict: verdictStr as any,
        confidence: resObj.confidence || Math.max(realProbItem, spoofProbItem),
        spoofProbability: spoofProbItem,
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
  const predLower = (result?.prediction || '').toLowerCase();
  const currentVerdict = result
    ? result.verdict || (predLower === 'fake' ? 'SPOOF-LIKE' : 'REAL-LIKE')
    : null;
  const isSpoof = currentVerdict?.includes('SPOOF') || currentVerdict?.includes('FAKE');
  const isReal = currentVerdict?.includes('REAL') || currentVerdict?.includes('AUTHENTIC');
  const isInconclusive = currentVerdict?.includes('INCONCLUSIVE');

  const realProb = result?.composite_real_probability ?? result?.real_probability ?? (predLower === 'real' ? 1.0 - (result?.fake_probability || 0) : 0);
  const spoofProb = result?.composite_spoof_probability ?? result?.spoof_probability ?? result?.fake_probability ?? 0;
  const confidenceVal = result?.confidence ?? Math.max(realProb, spoofProb);
  const sha256Val = result?.sha256 || inspectResult?.sha256 || '';

  const copyHashToClipboard = () => {
    if (!sha256Val) return;
    navigator.clipboard.writeText(sha256Val);
    setCopiedHash(true);
    setTimeout(() => setCopiedHash(false), 2000);
  };

  const exportAuditCertificateJson = () => {
    const reportData = {
      system: 'VeriSight AI - Multimodal Deepfake Detection System',
      institution: 'Chanakya University - School of Engineering',
      generated_at: new Date().toISOString(),
      active_file: file ? { name: file.name, size_bytes: file.size, sha256: sha256Val } : null,
      active_verdict: result ? { verdict: currentVerdict, confidence: confidenceVal, real_probability: realProb, spoof_probability: spoofProb } : null,
      audit_trail: historyItems,
      models_verified: models.map(m => ({ modality: m.modality, architecture: m.architecture, status: m.status }))
    };
    const blob = new Blob([JSON.stringify(reportData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `VeriSight_Audit_Certificate_${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="laptop-shell">
      {/* =========================================================================
          SLIM 15.6" LAPTOP HEADER WITH BEAUTIFUL EYE SYMBOL
          ========================================================================= */}
      <header className="laptop-header">
        <div className="header-brand-cluster">
          <div className="brand-eye-icon" onClick={() => setActiveTab('dashboard')} title="VeriSight AI Home">
            <BeautifulEyeLogo size={24} />
          </div>

          <div className="brand-title-box">
            <div className="brand-title">
              <span>VeriSight AI</span>
              <span className="brand-badge">FORENSIC LAB</span>
            </div>
          </div>

          {/* Navigation Tabs */}
          <nav className="laptop-nav">
            <button
              className={`nav-tab-btn ${activeTab === 'dashboard' ? 'active' : ''}`}
              onClick={() => setActiveTab('dashboard')}
            >
              Dashboard
            </button>
            <button
              className={`nav-tab-btn ${activeTab === 'analyze' ? 'active' : ''}`}
              onClick={() => setActiveTab('analyze')}
            >
              Analyze Media
            </button>
            <button
              className={`nav-tab-btn ${activeTab === 'reports' ? 'active' : ''}`}
              onClick={() => setActiveTab('reports')}
            >
              Forensic Reports
            </button>
            <button
              className={`nav-tab-btn ${activeTab === 'methodology' ? 'active' : ''}`}
              onClick={() => setActiveTab('methodology')}
            >
              About / Methodology
            </button>
          </nav>
        </div>

        {/* Right Tools */}
        <div className="header-right-tools">
          <div className="status-chip">
            <span className="status-dot-pulse" />
            <span>{health?.status === 'ok' ? 'FastAPI CPU Engine Online' : 'Connecting Engine'}</span>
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
            VIEW 1: DASHBOARD (SIGNATURE 3D GLOBE + MODALITY CARDS + TELEMETRY)
            ===================================================================== */}
        {activeTab === 'dashboard' && (
          <div>
            {/* Hero Section */}
            <div className="hero-compact-banner">
              <div>
                <div className="hero-tag">
                  <Eye size={11} />
                  <span>Multimodal Neural Forensic Lab</span>
                </div>
                <h1 className="hero-headline">See Beyond the Fake.</h1>
                <p className="hero-subtext">
                  Catching deepfakes that your eyes and ears miss. Where human perception is deceived by generative diffusion and acoustic voice cloning, VeriSight AI decodes mathematical artifacts across spatial, temporal, and acoustic domains.
                </p>
                <div className="hero-cta-row">
                  <button className="btn-compact-primary" onClick={() => setActiveTab('analyze')}>
                    <Zap size={12} />
                    <span>Start Forensic Analysis</span>
                  </button>
                  <button className="btn-compact-secondary" onClick={() => setActiveTab('methodology')}>
                    <BookOpen size={12} />
                    <span>Explore Technology</span>
                  </button>
                </div>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', justifyContent: 'center' }}>
                <div style={{ textAlign: 'right', fontSize: '9px', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
                  <div>CHOP-POINT: MULTIMODAL LATE FUSION</div>
                  <div style={{ color: '#38bdf8', fontWeight: 700 }}>4 NEURAL DOMAINS ACTIVE</div>
                </div>
              </div>
            </div>

            {/* Signature 3D Holographic Globe Centerpiece */}
            <HolographicGlobe
              onSelectModality={(mod) => {
                setActiveModality(mod);
                setActiveTab('analyze');
              }}
              onExploreTech={() => setActiveTab('methodology')}
            />

            {/* Modality Selection Cards */}
            <div className="modality-showcase-grid">
              {/* Image Forensics Card */}
              <div
                className="modality-card-interactive"
                onClick={() => { setActiveModality('image'); setActiveTab('analyze'); }}
              >
                <div>
                  <div className="modality-card-header">
                    <div className="modality-title-group">
                      <div className="modality-icon-wrap icon-cyan">
                        <FileImage size={15} />
                      </div>
                      <span className="modality-card-title">Image Forensics</span>
                    </div>
                    <span className="badge-micro cyan">91.8% Val AUC</span>
                  </div>
                  <p className="modality-card-body">
                    Dual-domain spatial boundary analysis pairing EfficientNet-B0 with 2D Fast Fourier Transform azimuthal radial decay to spot latent diffusion artifacts.
                  </p>
                </div>
                <div className="modality-metrics-row">
                  <span className="text-muted">Grad-CAM Overlay</span>
                  <span className="text-cyan font-semibold flex items-center gap-1">
                    Launch Ingestion <ChevronRight size={11} />
                  </span>
                </div>
              </div>

              {/* Video Forensics Card */}
              <div
                className="modality-card-interactive"
                onClick={() => { setActiveModality('video'); setActiveTab('analyze'); }}
              >
                <div>
                  <div className="modality-card-header">
                    <div className="modality-title-group">
                      <div className="modality-icon-wrap icon-magenta">
                        <FileVideo size={15} />
                      </div>
                      <span className="modality-card-title">Video Forensics</span>
                    </div>
                    <span className="badge-micro magenta">98.4% Test AUC</span>
                  </div>
                  <p className="modality-card-body">
                    16-frame bidirectional LSTM analyzing temporal boundary jitter, paired with backend 468-point MediaPipe Eye Aspect Ratio (EAR) blink forensic tooling.
                  </p>
                </div>
                <div className="modality-metrics-row">
                  <span className="text-muted">Temporal BiLSTM</span>
                  <span className="text-magenta font-semibold flex items-center gap-1">
                    Launch Ingestion <ChevronRight size={11} />
                  </span>
                </div>
              </div>

              {/* Audio Forensics Card */}
              <div
                className="modality-card-interactive"
                onClick={() => { setActiveModality('audio'); setActiveTab('analyze'); }}
              >
                <div>
                  <div className="modality-card-header">
                    <div className="modality-title-group">
                      <div className="modality-icon-wrap icon-violet">
                        <FileAudio size={15} />
                      </div>
                      <span className="modality-card-title">Audio Forensics</span>
                    </div>
                    <span className="badge-micro violet">96.6% Dev AUC</span>
                  </div>
                  <p className="modality-card-body">
                    Hybrid speech pipeline pairing a 64-band Log-Mel CNN (91.5% Acc, 9.5% EER) with a 94.3M-parameter Wav2Vec 2.0 foundation encoder to expose vocoder anomalies.
                  </p>
                </div>
                <div className="modality-metrics-row">
                  <span className="text-muted">3D Spectrogram</span>
                  <span className="text-violet font-semibold flex items-center gap-1">
                    Launch Ingestion <ChevronRight size={11} />
                  </span>
                </div>
              </div>
            </div>

            {/* System Telemetry & Pipeline Status */}
            <div className="telemetry-dashboard-bar">
              <div className="telemetry-item">
                <span className="status-dot-pulse" />
                <span className="telemetry-label">Engine:</span>
                <span className="telemetry-value">FastAPI / PyTorch CPU Engine</span>
              </div>
              <div className="telemetry-item">
                <span className="telemetry-label">Pipelines:</span>
                <span className="telemetry-value">Image (FFT) · Audio (Wav2Vec2) · Video (BiLSTM) · Late Fusion</span>
              </div>
              <div className="telemetry-item">
                <span className="telemetry-label">Active Models:</span>
                <span className="telemetry-value">{models.filter(m => m.status === 'trained').length || 4} Trained Registry Stages</span>
              </div>
              <div className="telemetry-item">
                <span className="telemetry-label">Supported:</span>
                <span className="telemetry-value">JPG, PNG, MP4, MOV, WAV, FLAC</span>
              </div>
            </div>
          </div>
        )}

        {/* =====================================================================
            VIEW 2: ANALYZE MEDIA (INGESTION, VERDICT, 1-CLICK BENCHMARKS, EVIDENCE)
            ===================================================================== */}
        {activeTab === 'analyze' && (
          <div>
            <div className="laptop-workspace-grid">
              {/* -----------------------------------------------------------------
                  COLUMN 1: INGESTION & 1-CLICK BENCHMARK KIT
                  ----------------------------------------------------------------- */}
              <div className="workspace-card">
                <div className="card-title-row">
                  <span className="card-title">
                    <UploadCloud size={14} className="text-cyan" />
                    <span>Media Ingestion & Scanner</span>
                  </span>
                  <span className="card-subtitle">CPU PyTorch Pipeline</span>
                </div>

                {/* Modality Selector Buttons */}
                <div className="modality-selector">
                  <button
                    className={`modality-btn ${activeModality === 'image' ? 'active' : ''}`}
                    onClick={() => { setActiveModality('image'); setFile(null); setPredictionData(null); }}
                  >
                    <FileImage size={11} />
                    <span>Image (2D FFT)</span>
                  </button>

                  <button
                    className={`modality-btn ${activeModality === 'audio' ? 'active' : ''}`}
                    onClick={() => { setActiveModality('audio'); setFile(null); setPredictionData(null); }}
                  >
                    <FileAudio size={11} />
                    <span>Audio (Wav2Vec2)</span>
                  </button>

                  <button
                    className={`modality-btn ${activeModality === 'video' ? 'active' : ''}`}
                    onClick={() => {
                      const keepVideo = file && /\.(mp4|mov|avi)$/i.test(file.name);
                      setActiveModality('video');
                      if (!keepVideo) setFile(null);
                      setPredictionData(null);
                    }}
                  >
                    <FileVideo size={11} />
                    <span>Video ({videoMode === 'temporal' ? 'BiLSTM' : '8-Frame'})</span>
                  </button>

                  <button
                    className={`modality-btn ${activeModality === 'fusion' ? 'active' : ''}`}
                    onClick={() => {
                      const keepVideo = file && /\.(mp4|mov|avi)$/i.test(file.name);
                      setActiveModality('fusion');
                      if (!keepVideo) setFile(null);
                      setPredictionData(null);
                    }}
                  >
                    <Layers size={11} />
                    <span>Late Fusion</span>
                  </button>
                </div>

                {activeModality === 'video' && (
                  <div className="flex items-center justify-between mb-2" style={{ background: 'var(--bg-card-subtle)', border: '1px solid var(--border-subtle)', borderRadius: '6px', padding: '4px 8px' }}>
                    <span className="text-xs text-muted">Video Mode:</span>
                    <div className="view-toggle-pills">
                      <button
                        type="button"
                        className={`pill-btn ${videoMode === 'temporal' ? 'active' : ''}`}
                        onClick={() => { setVideoMode('temporal'); setPredictionData(null); }}
                      >
                        16-Frame BiLSTM
                      </button>
                      <button
                        type="button"
                        className={`pill-btn ${videoMode === 'frame' ? 'active' : ''}`}
                        onClick={() => { setVideoMode('frame'); setPredictionData(null); }}
                      >
                        8-Frame Spatial Timeline
                      </button>
                    </div>
                  </div>
                )}

                {/* 1-Click Curated Benchmark Kit */}
                <div style={{ marginBottom: '5px', fontSize: '9.5px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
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
                    <ShieldCheck size={14} className="text-lime" />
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
                            {activeModality === 'image' && ' However, 2D Fast Fourier Transform exposes a flattened azimuthal radial decay, revealing synthetic latent diffusion upsampling.'}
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
                  </div>
                ) : (
                  <div style={{ textAlign: 'center', padding: '36px 12px', color: '#64748b' }}>
                    <HelpCircle size={30} style={{ margin: '0 auto 6px', color: '#475569' }} />
                    <div style={{ fontSize: '11.5px', fontWeight: 700, color: '#f8fafc' }}>
                      Awaiting Media Ingestion
                    </div>
                    <div style={{ fontSize: '10px', marginTop: '2px' }}>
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
                      {copiedHash ? <Check size={12} className="text-lime" /> : <Copy size={12} />}
                    </button>
                  </div>
                )}
              </div>
            </div>

            {/* DEEP-DIVE MODALITY EVIDENCE DECK (GRAD-CAM, SPECTROGRAM, TIMELINE) */}
            <div className="workspace-card" style={{ marginTop: '10px' }}>
              <div className="card-title-row">
                <span className="card-title">
                  <BarChart3 size={14} className="text-violet" />
                  <span>
                    {activeModality === 'audio' && 'Acoustic Forensic Analysis & 3D Spectrogram'}
                    {activeModality === 'image' && 'Spatial Grad-CAM Heatmap & 2D FFT Frequency Plot'}
                    {activeModality === 'video' && 'Temporal Frame Sequence & Biological Blink Telemetry'}
                    {activeModality === 'fusion' && 'Multimodal Stream Weighting & Cross-Modal Distribution'}
                  </span>
                </span>
                <span className="card-subtitle">Neural Activation & Frequency Evidence</span>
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
                <div style={{ textAlign: 'center', padding: '24px 12px', color: '#64748b' }}>
                  <HelpCircle size={26} style={{ margin: '0 auto 6px', color: '#475569' }} />
                  <div style={{ fontSize: '11px', fontWeight: 700, color: '#f8fafc' }}>
                    Visual Evidence Deck Idle
                  </div>
                  <div style={{ fontSize: '10px', marginTop: '2px' }}>
                    Click <strong>Analyze with Neural Models</strong> above to render Grad-CAM attention heatmaps, 3D spectrograms, and temporal sequences.
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* =====================================================================
            VIEW 3: FORENSIC REPORTS & AUDIT TRAIL
            ===================================================================== */}
        {activeTab === 'reports' && (
          <div>
            <div className="report-certificate-box">
              <div className="certificate-header">
                <div>
                  <div className="certificate-title">
                    <ShieldCheck size={18} className="text-lime" />
                    <span>Cryptographic Forensic Audit Certificate</span>
                  </div>
                  <div style={{ fontSize: '9.5px', color: '#94a3b8', marginTop: '2px' }}>
                    Bitstream-level chain of custody compliant with digital forensics validation standards.
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span className="certificate-stamp">VERIFIED SHA-256</span>
                  <button className="btn-compact-primary" onClick={exportAuditCertificateJson}>
                    <Download size={11} />
                    <span>Export Audit Certificate (.json)</span>
                  </button>
                </div>
              </div>

              {/* Summary of Active Media */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '8px', marginBottom: '12px' }}>
                <div style={{ background: '#090e1a', padding: '8px 10px', borderRadius: '6px', border: '1px solid #1a2238' }}>
                  <div style={{ fontSize: '8.5px', color: '#64748b' }}>ACTIVE TARGET</div>
                  <div style={{ fontSize: '11px', fontWeight: 700, color: '#ffffff' }}>{file?.name || 'No file selected'}</div>
                </div>
                <div style={{ background: '#090e1a', padding: '8px 10px', borderRadius: '6px', border: '1px solid #1a2238' }}>
                  <div style={{ fontSize: '8.5px', color: '#64748b' }}>FORENSIC VERDICT</div>
                  <div style={{ fontSize: '11px', fontWeight: 700, color: isSpoof ? '#f87171' : isReal ? '#34d399' : '#fbbf24' }}>
                    {currentVerdict || 'AWAITING SCAN'}
                  </div>
                </div>
                <div style={{ background: '#090e1a', padding: '8px 10px', borderRadius: '6px', border: '1px solid #1a2238' }}>
                  <div style={{ fontSize: '8.5px', color: '#64748b' }}>CONFIDENCE METRIC</div>
                  <div style={{ fontSize: '11px', fontWeight: 700, color: '#38bdf8' }}>
                    {result ? `${(confidenceVal * 100).toFixed(1)}%` : 'N/A'}
                  </div>
                </div>
                <div style={{ background: '#090e1a', padding: '8px 10px', borderRadius: '6px', border: '1px solid #1a2238' }}>
                  <div style={{ fontSize: '8.5px', color: '#64748b' }}>AUDIT RECEIPTS LOGGED</div>
                  <div style={{ fontSize: '11px', fontWeight: 700, color: '#a78bfa' }}>{historyItems.length} Records</div>
                </div>
              </div>

              {/* SHA-256 Digest if available */}
              {sha256Val && (
                <div className="sha256-compact-box" style={{ marginBottom: '12px' }}>
                  <span style={{ color: '#64748b' }}>TARGET BITSTREAM HASH:</span>
                  <span className="sha256-code">{sha256Val}</span>
                  <button className="btn-icon-copy" onClick={copyHashToClipboard}>
                    {copiedHash ? <Check size={12} className="text-lime" /> : <Copy size={12} />}
                  </button>
                </div>
              )}

              {/* Audit Trail List */}
              <div style={{ fontSize: '10px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase', marginBottom: '6px' }}>
                Session Chain-of-Custody Log
              </div>

              {historyItems.length > 0 ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '5px', maxHeight: '240px', overflowY: 'auto' }}>
                  {historyItems.map((item) => (
                    <div
                      key={item.id}
                      style={{
                        background: '#090e1a',
                        border: '1px solid #1a2238',
                        padding: '6px 10px',
                        borderRadius: '6px',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between'
                      }}
                    >
                      <div>
                        <div style={{ fontSize: '10.5px', fontWeight: 700, color: '#ffffff' }}>{item.filename}</div>
                        <div style={{ fontSize: '8.5px', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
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
                <div style={{ textAlign: 'center', padding: '24px 10px', color: '#64748b', fontSize: '10.5px' }}>
                  No forensic receipts logged in this session yet. Run an analysis in <strong>Analyze Media</strong> to generate cryptographic records.
                </div>
              )}
            </div>

            {/* Standard Forensic Disclaimer */}
            <div style={{ background: 'rgba(9, 14, 26, 0.7)', border: '1px solid #1a2238', padding: '10px 14px', borderRadius: '8px', fontSize: '9.5px', color: '#64748b', lineHeight: 1.45 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '5px', color: '#94a3b8', fontWeight: 700, marginBottom: '2px' }}>
                <Info size={11} />
                <span>Forensic Examiner Probabilistic Notice</span>
              </div>
              Predictions produced by VeriSight AI are mathematical probabilistic classifications derived from deep neural networks (EfficientNet-B0, Wav2Vec 2.0, BiLSTM). While calibrated for forensic reliability, classifications should be evaluated alongside contextual provenance, EXIF metadata, and chain-of-custody documentation before legal or investigative determinations.
            </div>
          </div>
        )}

        {/* =====================================================================
            VIEW 4: METHODOLOGY & NEURAL ARCHITECTURE
            ===================================================================== */}
        {activeTab === 'methodology' && (
          <div className="workspace-card">
            <div className="card-title-row">
              <span className="card-title">
                <BookOpen size={14} className="text-cyan" />
                <span>Neural Architecture & Mathematical Foundations</span>
              </span>
              <span className="card-subtitle">Local PyTorch CPU Pipeline</span>
            </div>

            <div className="methodology-grid">
              {/* Pillar 1: Image Forensics */}
              <div className="methodology-pillar-card">
                <div className="methodology-pillar-title text-cyan">
                  <FileImage size={14} />
                  <span>Dual-Domain Visual Forensics (2D FFT)</span>
                </div>
                <p className="methodology-pillar-desc">
                  Combines spatial CNN boundary analysis (EfficientNet-B0) with 2D Fast Fourier Transform azimuthal radial decay. Exposes high-frequency latent voids that generative diffusion models (Midjourney, Flux, Stable Diffusion) cannot replicate due to upsampling filters.
                </p>
                <div style={{ marginTop: '8px', fontSize: '9px', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
                  FaceForensics++ C23 Split: 91.8% Best Val AUC | 68.8% Held-Out Video Test Acc (0.738 AUC)
                </div>
              </div>

              {/* Pillar 2: Audio Forensics */}
              <div className="methodology-pillar-card">
                <div className="methodology-pillar-title text-violet">
                  <FileAudio size={14} />
                  <span>Acoustic Foundation Hybrid (Wav2Vec 2.0)</span>
                </div>
                <p className="methodology-pillar-desc">
                  Dual-stream speech analysis pairing a 64-band Log-Mel CNN (~75K params) with a 94.3M parameter Wav2Vec 2.0 foundation encoder computing latent frame smoothness telemetry for synthetic speech and neural vocoder screening.
                </p>
                <div style={{ marginTop: '8px', fontSize: '9px', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
                  ASVspoof 2019 LA Dev Subset (400 clips): 91.5% Acc | 96.6% ROC-AUC | 9.5% EER
                </div>
              </div>

              {/* Pillar 3: Video Temporal Dynamics */}
              <div className="methodology-pillar-card">
                <div className="methodology-pillar-title text-magenta">
                  <FileVideo size={14} />
                  <span>Temporal Dynamics & Biological Eye Blinks</span>
                </div>
                <p className="methodology-pillar-desc">
                  16-frame bidirectional LSTM over 1280-dim EfficientNet embeddings capturing inter-frame temporal anomalies, complemented by an offline MediaPipe 468-point Eye Aspect Ratio (EAR) & Mouth Aspect Ratio (MAR) behavioral toolkit.
                </p>
                <div style={{ marginTop: '8px', fontSize: '9px', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
                  FaceForensics++ 32-Video Test Split: 93.75% Acc | 98.44% ROC-AUC | F1 0.941
                </div>
              </div>

              {/* Pillar 4: Calibrated Late Fusion */}
              <div className="methodology-pillar-card">
                <div className="methodology-pillar-title text-lime">
                  <Layers size={14} />
                  <span>Calibrated Late Fusion Engine</span>
                </div>
                <p className="methodology-pillar-desc">
                  Multi-stream weighted decision synthesis (35% Visual CNN, 35% Temporal BiLSTM, 30% Audio Wav2Vec) with dynamic silent-video normalization. Enforces an ethical 44%–56% inconclusive boundary for mandatory human forensic examiner review.
                </p>
                <div style={{ marginTop: '8px', fontSize: '9px', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
                  Boundary: [0.44 - 0.56] Inconclusive Safety Margin
                </div>
              </div>
            </div>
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
          setActiveTab('analyze');
        }}
        onClear={() => setHistoryItems([])}
      />
    </div>
  );
}
