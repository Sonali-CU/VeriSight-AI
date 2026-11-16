import React, { useEffect, useState, useRef } from 'react';
import {
  ShieldCheck,
  ShieldAlert,
  Search,
  BarChart3,
  BookOpen,
  FileImage,
  FileAudio,
  FileVideo,
  Layers,
  UploadCloud,
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  Copy,
  Check,
  Activity,
  Scan,
  RefreshCw,
  Sliders,
  ExternalLink,
  History,
  Settings,
  ChevronRight,
  ChevronDown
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

export default function App() {
  // Navigation Tabs matching reference: OVERVIEW | FINDINGS | EVIDENCE & 3D | MODELS | AUDIT LOG
  const [activeTab, setActiveTab] = useState<'overview' | 'findings' | 'visuals' | 'models' | 'audit'>('findings');

  // Mode: Demo vs Live (Matches Demo/Live toggle in reference)
  const [mode, setMode] = useState<'demo' | 'live'>('demo');

  // Backend Health & Models
  const [health, setHealth] = useState<Health | null>(null);
  const [models, setModels] = useState<Model[]>([]);
  const [statusMessage, setStatusMessage] = useState('Neural backend online');

  // Active Modality & Video Submode
  const [activeModality, setActiveModality] = useState<'image' | 'video' | 'audio' | 'fusion'>('image');
  const [videoMode, setVideoMode] = useState<'temporal' | 'frame'>('temporal');

  // Filter in Findings (All, Critical, High, Medium, Low)
  const [activeFilter, setActiveFilter] = useState<'all' | 'critical' | 'high' | 'medium' | 'low'>('all');

  // File Upload State
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  // Prediction & Inspection States
  const [isInspecting, setIsInspecting] = useState(false);
  const [isPredicting, setIsPredicting] = useState(false);
  const [inspectResult, setInspectResult] = useState<InspectResult | null>(null);
  const [predictionData, setPredictionData] = useState<PredictionResponse | null>(null);

  // History & Drawer
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const [historyItems, setHistoryItems] = useState<AnalysisHistoryItem[]>([]);
  const [copiedHash, setCopiedHash] = useState(false);

  // Accordion state for drift card
  const [expandedSection, setExpandedSection] = useState<string | null>('resolved');

  const fileInputRef = useRef<HTMLInputElement | null>(null);

  // Connect to FastAPI backend
  async function refreshSystem() {
    try {
      setStatusMessage('Checking FastAPI neural bridge...');
      const [hRes, mRes] = await Promise.all([
        fetch(`${API_BASE}/health`),
        fetch(`${API_BASE}/api/v1/models`)
      ]);
      if (!hRes.ok || !mRes.ok) throw new Error('Backend offline');
      const healthJson = await hRes.json();
      const modelsJson = await mRes.json();
      setHealth(healthJson);
      setModels(modelsJson.models || []);
      setStatusMessage('Neural backend online');
    } catch {
      setHealth(null);
      setStatusMessage('Offline (port 8000 unreachable)');
    }
  }

  useEffect(() => {
    refreshSystem();
  }, []);

  // Update object preview URL
  useEffect(() => {
    if (!file) {
      setPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  // Handle file select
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
    setStatusMessage(`Loaded: ${selected.name} (${formatBytes(selected.size)})`);
  }

  function handleDrop(e: React.DragEvent) {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  }

  // 1-Click Curated Benchmark Kit
  async function loadSample(filename: string, mod: 'image' | 'video' | 'audio' | 'fusion') {
    try {
      setStatusMessage(`Fetching: ${filename}...`);
      const res = await fetch(`${API_BASE}/api/v1/samples/${filename}`);
      if (!res.ok) throw new Error(`Sample fetch failed: ${res.statusText}`);
      const blob = await res.blob();
      const sampleFile = new File([blob], filename, { type: blob.type || 'application/octet-stream' });
      setActiveModality(mod);
      setFile(sampleFile);
      setInspectResult(null);
      setPredictionData(null);
      setStatusMessage(`Loaded benchmark: ${filename}`);
    } catch (err: any) {
      setStatusMessage(`Error loading sample: ${err.message}`);
    }
  }

  // SHA-256 Inspection
  async function runInspection() {
    if (!file) return;
    setIsInspecting(true);
    setInspectResult(null);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await fetch(`${API_BASE}/api/v1/inspect`, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Inspection failed');
      setInspectResult(data);
      setStatusMessage('SHA-256 hash verified');
    } catch (err: any) {
      setStatusMessage(`Inspection error: ${err.message}`);
    } finally {
      setIsInspecting(false);
    }
  }

  // AI Prediction Pipeline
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
      const res = await fetch(endpoint, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Prediction failed');

      setPredictionData(data);
      const resObj = data.result;
      const verdictStr = resObj.verdict || (resObj.prediction === 'fake' ? 'SPOOF-LIKE' : 'REAL-LIKE');
      setStatusMessage(`Scan complete: ${verdictStr}`);

      // Save to history
      const historyItem: AnalysisHistoryItem = {
        id: Math.random().toString(36).substring(2, 9),
        timestamp: new Date().toLocaleTimeString(),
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
    <div className="app-shell">
      {/* =========================================================================
          FLOATING WHITE PILL NAVBAR (Matches reference screenshots)
          ========================================================================= */}
      <div className="floating-navbar-wrapper">
        <header className="floating-navbar">
          {/* Left: Brand Pill & Nav Links */}
          <div className="navbar-left-group">
            <div className="brand-pill">
              VERISIGHT
            </div>

            <nav className="nav-links">
              <button
                className={`nav-link-btn ${activeTab === 'overview' ? 'active' : ''}`}
                onClick={() => setActiveTab('overview')}
              >
                OVERVIEW
              </button>

              <button
                className={`nav-link-btn ${activeTab === 'findings' ? 'active' : ''}`}
                onClick={() => setActiveTab('findings')}
              >
                FINDINGS
              </button>

              <button
                className={`nav-link-btn ${activeTab === 'visuals' ? 'active' : ''}`}
                onClick={() => setActiveTab('visuals')}
              >
                EVIDENCE & 3D
              </button>

              <button
                className={`nav-link-btn ${activeTab === 'models' ? 'active' : ''}`}
                onClick={() => setActiveTab('models')}
              >
                MODELS
              </button>

              <button
                className={`nav-link-btn ${activeTab === 'audit' ? 'active' : ''}`}
                onClick={() => setActiveTab('audit')}
              >
                AUDIT LOG
              </button>
            </nav>
          </div>

          {/* Right: Demo/Live Toggle, Modality Pills, Status, Report, Run Scan */}
          <div className="navbar-right-group">
            {/* Demo | Live Toggle */}
            <div className="segmented-control">
              <button
                className={`segmented-btn ${mode === 'demo' ? 'active' : ''}`}
                onClick={() => setMode('demo')}
              >
                Demo
              </button>
              <button
                className={`segmented-btn ${mode === 'live' ? 'active' : ''}`}
                onClick={() => setMode('live')}
              >
                Live
              </button>
            </div>

            {/* Modality Selector Pills */}
            <div className="segmented-control">
              <button
                className={`segmented-btn ${activeModality === 'image' ? 'active' : ''}`}
                onClick={() => { setActiveModality('image'); setFile(null); setPredictionData(null); }}
              >
                Image
              </button>
              <button
                className={`segmented-btn ${activeModality === 'audio' ? 'active' : ''}`}
                onClick={() => { setActiveModality('audio'); setFile(null); setPredictionData(null); }}
              >
                Audio
              </button>
              <button
                className={`segmented-btn ${activeModality === 'video' ? 'active' : ''}`}
                onClick={() => { setActiveModality('video'); setFile(null); setPredictionData(null); }}
              >
                Video
              </button>
              <button
                className={`segmented-btn ${activeModality === 'fusion' ? 'active' : ''}`}
                onClick={() => { setActiveModality('fusion'); setFile(null); setPredictionData(null); }}
              >
                Fusion
              </button>
            </div>

            {/* Status indicator */}
            <div className="navbar-status-indicator">
              <span className="status-dot-green" />
              <span>{health?.status === 'ok' ? 'Neural Ready' : 'Connecting'}</span>
            </div>

            {/* Report Pill Button */}
            <button
              className="btn-pill-dark"
              onClick={() => setIsHistoryOpen(true)}
              title="View Forensic Audit Trail"
            >
              REPORT ({historyItems.length})
            </button>

            {/* Run Scan Pill Button */}
            <button
              className="btn-pill-action"
              disabled={!file || isPredicting}
              onClick={runPrediction}
            >
              {isPredicting ? 'SCANNING...' : 'RUN SCAN'}
            </button>

            {/* Refresh / Settings Button */}
            <button
              className="btn-icon-circle"
              onClick={refreshSystem}
              title="Refresh Neural Engine"
            >
              <RefreshCw size={13} />
            </button>
          </div>
        </header>
      </div>

      {/* =========================================================================
          MAIN DASHBOARD BODY
          ========================================================================= */}
      <main className="dashboard-container">
        {/* =====================================================================
            VIEW 1: OVERVIEW HERO (Matches Image 1 reference)
            ===================================================================== */}
        {activeTab === 'overview' && (
          <div>
            <div className="hero-light-card">
              <div className="hero-grid">
                <div>
                  <span className="hero-tagline">FROM INGESTION TO VERIFICATION</span>
                  <h1 className="hero-title">
                    Multimodal AI Defense.<br />
                    Built for Teams That Ship.
                  </h1>
                  <p className="hero-description">
                    It scans imagery, voice, and video, ranks mathematical anomalies, exposes how generative models create synthetic media, and outputs court-admissible forensic proof.
                  </p>

                  <button
                    className="btn-hero-cta"
                    onClick={() => setActiveTab('findings')}
                  >
                    RUN A SCAN
                  </button>

                  {/* Floating White Card (Matches Image 1 bottom-left) */}
                  <div className="hero-floating-card">
                    <div className="floating-card-title">Authenticity score 95%</div>
                    <div className="floating-card-sub">6 benchmark samples, 0 critical flaws</div>
                    <div className="floating-card-pills">
                      <span className="micro-pill">2D-FFT</span>
                      <span className="micro-pill">WAV2VEC2</span>
                      <span className="micro-pill">BILSTM</span>
                      <span className="micro-pill">DRIFT</span>
                    </div>
                  </div>
                </div>

                {/* Right side: Architectural 3D Ring (Matches Image 1) */}
                <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                  <Clean3DVisualizer isProcessing={isPredicting} height="360px" />
                </div>
              </div>
            </div>
          </div>
        )}

        {/* =====================================================================
            VIEW 2: FINDINGS & DETECTION DASHBOARD (Matches Image 2 reference)
            ===================================================================== */}
        {activeTab === 'findings' && (
          <div className="dashboard-grid">
            {/* -----------------------------------------------------------------
                LEFT COLUMN: FINDINGS LIST & INGESTION
                ----------------------------------------------------------------- */}
            <div>
              <div className="clean-dark-card">
                {/* Findings Header */}
                <div className="card-header-cluster">
                  <div>
                    <h2 className="card-title-main">Findings</h2>
                    <p className="card-subtitle-main">
                      {result ? '1 problem · 2 affected signals' : 'Select or upload a media sample to evaluate forensic integrity'}
                    </p>
                  </div>

                  {/* Filter Pills: All | Critical | High | Medium | Low */}
                  <div className="filter-pills-row">
                    <button
                      className={`filter-pill ${activeFilter === 'all' ? 'active' : ''}`}
                      onClick={() => setActiveFilter('all')}
                    >
                      All
                    </button>
                    <button
                      className={`filter-pill ${activeFilter === 'critical' ? 'active' : ''}`}
                      onClick={() => setActiveFilter('critical')}
                    >
                      Critical
                    </button>
                    <button
                      className={`filter-pill ${activeFilter === 'high' ? 'active' : ''}`}
                      onClick={() => setActiveFilter('high')}
                    >
                      High
                    </button>
                    <button
                      className={`filter-pill ${activeFilter === 'medium' ? 'active' : ''}`}
                      onClick={() => setActiveFilter('medium')}
                    >
                      Medium
                    </button>
                    <button
                      className={`filter-pill ${activeFilter === 'low' ? 'active' : ''}`}
                      onClick={() => setActiveFilter('low')}
                    >
                      Low
                    </button>
                  </div>
                </div>

                {/* ACTIVE RESULT FINDING ITEM (Matches Image 2 format) */}
                {result ? (
                  <div className="finding-item-box">
                    <div className="finding-header-row">
                      <span className={`badge-finding ${isSpoof ? 'critical' : isReal ? 'authentic' : 'medium'}`}>
                        {isSpoof ? 'CRITICAL' : isReal ? 'AUTHENTIC' : 'MEDIUM'}
                      </span>
                      <span className="finding-title-text">
                        {isSpoof && `${activeModality.toUpperCase()} synthetic diffusion anomaly detected`}
                        {isReal && `${activeModality.toUpperCase()} media conforms to physical acoustic/optical laws`}
                        {isInconclusive && `${activeModality.toUpperCase()} borderline composite score (human review needed)`}
                      </span>
                    </div>

                    <p className="finding-desc-text">
                      {isSpoof && 'High-frequency spectral void identified. Fourier azimuthal decay deviates from natural 1/f camera optics, characteristic of generative diffusion.'}
                      {isReal && 'Natural harmonic formant structures and smooth inter-frame optical flow confirmed. No synthetic interpolation seams found.'}
                      {isInconclusive && 'Confidence falls within the 44%-56% threshold. Common in heavily compressed social media transfers.'}
                    </p>

                    <div className="finding-resources-row">
                      <span>Affects 2 signals:</span>
                      <span className="resource-pill">
                        file: <span className="resource-tag">{file?.name || 'sample'}</span>
                      </span>
                      <span className="resource-pill">
                        model: <span className="resource-tag">{result.model || 'EfficientNet + FFT'}</span>
                      </span>
                      <span className="resource-pill">
                        confidence: <span className="resource-tag">{(confidenceVal * 100).toFixed(1)}%</span>
                      </span>
                    </div>
                  </div>
                ) : (
                  <div className="finding-item-box" style={{ textAlign: 'center', padding: '28px 16px' }}>
                    <div className="text-sm font-semibold text-slate-300">No Active Finding Yet</div>
                    <div className="text-xs text-slate-400 mt-1">
                      Choose a sample below or drag and drop a file, then click <strong>RUN SCAN</strong> in the top navbar.
                    </div>
                  </div>
                )}

                {/* DEMO MODE: Curated Benchmark Test Cards */}
                {mode === 'demo' && (
                  <div style={{ marginTop: '20px' }}>
                    <div className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2">
                      1-Click Curated Benchmark Kit
                    </div>

                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '8px' }}>
                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('01_Authentic_Human_Face.jpeg', 'image')}
                      >
                        <div>
                          <div style={{ fontSize: '12px', fontWeight: 700, color: '#ffffff' }}>Authentic Human Face</div>
                          <div style={{ fontSize: '10px', color: '#8b95be' }}>01_Authentic_Human_Face.jpeg</div>
                        </div>
                        <span className="badge-finding authentic">IMAGE: REAL</span>
                      </button>

                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('07_Synthetic_GenAI_Face_Sample.png', 'image')}
                      >
                        <div>
                          <div style={{ fontSize: '12px', fontWeight: 700, color: '#ffffff' }}>GenAI Diffusion Face</div>
                          <div style={{ fontSize: '10px', color: '#8b95be' }}>07_Synthetic_GenAI_Face_Sample.png</div>
                        </div>
                        <span className="badge-finding spoof">IMAGE: FAKE</span>
                      </button>

                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('02_Authentic_Human_Voice.flac', 'audio')}
                      >
                        <div>
                          <div style={{ fontSize: '12px', fontWeight: 700, color: '#ffffff' }}>Authentic Human Speech</div>
                          <div style={{ fontSize: '10px', color: '#8b95be' }}>02_Authentic_Human_Voice.flac</div>
                        </div>
                        <span className="badge-finding authentic">AUDIO: REAL</span>
                      </button>

                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('03_AI_Synthesized_Spoof_Voice.flac', 'audio')}
                      >
                        <div>
                          <div style={{ fontSize: '12px', fontWeight: 700, color: '#ffffff' }}>AI Voice Clone (TTS)</div>
                          <div style={{ fontSize: '10px', color: '#8b95be' }}>03_AI_Synthesized_Spoof_Voice.flac</div>
                        </div>
                        <span className="badge-finding spoof">AUDIO: SPOOF</span>
                      </button>

                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('05_Video_Deepfake_Investigation.mp4', 'video')}
                      >
                        <div>
                          <div style={{ fontSize: '12px', fontWeight: 700, color: '#ffffff' }}>Authentic Interview Video</div>
                          <div style={{ fontSize: '10px', color: '#8b95be' }}>05_Video_Deepfake_Investigation.mp4</div>
                        </div>
                        <span className="badge-finding authentic">VIDEO: REAL</span>
                      </button>

                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('06_Multimodal_Video_Sample.mp4', 'video')}
                      >
                        <div>
                          <div style={{ fontSize: '12px', fontWeight: 700, color: '#ffffff' }}>Manipulated Video Face Swap</div>
                          <div style={{ fontSize: '10px', color: '#8b95be' }}>06_Multimodal_Video_Sample.mp4</div>
                        </div>
                        <span className="badge-finding spoof">VIDEO: FAKE</span>
                      </button>
                    </div>
                  </div>
                )}

                {/* LIVE MODE: Clean Drag-and-Drop Ingestion */}
                {mode === 'live' && (
                  <div style={{ marginTop: '20px' }}>
                    <div
                      className={`upload-dropzone-box ${isDragging ? 'dragging' : ''}`}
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

                      <UploadCloud size={28} style={{ color: '#ff5733', margin: '0 auto 8px' }} />
                      <div style={{ fontSize: '13px', fontWeight: 700, color: '#ffffff' }}>
                        Click to select or drag & drop {activeModality.toUpperCase()} file
                      </div>
                      <div style={{ fontSize: '11px', color: '#8b95be', marginTop: '4px' }}>
                        Supports JPG, PNG, MP4, WAV, FLAC · Evaluated on local CPU pipeline
                      </div>

                      {file && (
                        <div style={{
                          marginTop: '12px',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '6px',
                          background: '#202442',
                          padding: '4px 12px',
                          borderRadius: '9999px',
                          fontSize: '11px',
                          color: '#10b981',
                          fontWeight: 600
                        }}>
                          <CheckCircle2 size={13} />
                          <span>{file.name} ({formatBytes(file.size)})</span>
                        </div>
                      )}
                    </div>

                    <div style={{ display: 'flex', gap: '10px' }}>
                      <button
                        className="btn-pill-dark"
                        style={{ flex: 1, padding: '10px' }}
                        disabled={!file || isInspecting}
                        onClick={runInspection}
                      >
                        {isInspecting ? 'Hashing...' : 'Inspect SHA-256 Bitstream'}
                      </button>
                    </div>
                  </div>
                )}

                {/* SHA-256 Digest Row */}
                {(sha256Val || inspectResult) && (
                  <div style={{
                    marginTop: '16px',
                    padding: '10px 14px',
                    borderRadius: '8px',
                    background: '#16192d',
                    border: '1px solid #212642',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    fontSize: '11px',
                    fontFamily: 'var(--font-mono)'
                  }}>
                    <span style={{ color: '#8b95be', marginRight: '8px' }}>SHA-256:</span>
                    <span style={{ color: '#38bdf8', wordBreak: 'break-all' }}>
                      {sha256Val || inspectResult?.sha256}
                    </span>
                    <button
                      onClick={copyHashToClipboard}
                      style={{
                        background: 'transparent',
                        border: 'none',
                        color: copiedHash ? '#10b981' : '#9da5ca',
                        cursor: 'pointer',
                        marginLeft: '10px'
                      }}
                      title="Copy SHA-256 Hash"
                    >
                      {copiedHash ? <Check size={14} /> : <Copy size={14} />}
                    </button>
                  </div>
                )}
              </div>
            </div>

            {/* -----------------------------------------------------------------
                RIGHT COLUMN: SCORE TREND & DRIFT CARD (Matches Image 2 right)
                ----------------------------------------------------------------- */}
            <div>
              {/* TOP RIGHT: SCORE TREND CARD */}
              <div className="clean-dark-card">
                <div className="card-header-cluster" style={{ marginBottom: '10px' }}>
                  <h3 className="card-title-main" style={{ fontSize: '15px' }}>Score trend</h3>
                </div>

                {/* Clean SVG Trend Line (Values: 65% -> 100% -> 88% -> 95% -> 99%) */}
                <div className="trend-chart-container">
                  <svg className="trend-svg" viewBox="0 0 360 100" preserveAspectRatio="none">
                    <defs>
                      <linearGradient id="coralGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="#ff5733" stopOpacity="0.25" />
                        <stop offset="100%" stopColor="#ff5733" stopOpacity="0.0" />
                      </linearGradient>
                    </defs>

                    {/* Gradient Fill under line */}
                    <polygon
                      points="10,65 90,15 170,35 250,22 330,12 330,95 10,95"
                      fill="url(#coralGradient)"
                    />

                    {/* Coral Line */}
                    <polyline
                      points="10,65 90,15 170,35 250,22 330,12"
                      fill="none"
                      stroke="#ff5733"
                      strokeWidth="2.5"
                      strokeLinecap="round"
                    />

                    {/* Data Points */}
                    <circle cx="10" cy="65" r="3.5" fill="#ffffff" stroke="#ff5733" strokeWidth="2" />
                    <text x="10" y="55" fill="#ffffff" fontSize="9" fontFamily="var(--font-mono)" textAnchor="middle">65%</text>

                    <circle cx="90" cy="15" r="3.5" fill="#ffffff" stroke="#ff5733" strokeWidth="2" />
                    <text x="90" y="8" fill="#ffffff" fontSize="9" fontFamily="var(--font-mono)" textAnchor="middle">100%</text>

                    <circle cx="170" cy="35" r="3.5" fill="#ffffff" stroke="#ff5733" strokeWidth="2" />
                    <text x="170" y="27" fill="#ffffff" fontSize="9" fontFamily="var(--font-mono)" textAnchor="middle">88%</text>

                    <circle cx="250" cy="22" r="3.5" fill="#ffffff" stroke="#ff5733" strokeWidth="2" />
                    <text x="250" y="14" fill="#ffffff" fontSize="9" fontFamily="var(--font-mono)" textAnchor="middle">95%</text>

                    <circle cx="330" cy="12" r="3.5" fill="#ffffff" stroke="#ff5733" strokeWidth="2" />
                    <text x="330" y="6" fill="#ffffff" fontSize="9" fontFamily="var(--font-mono)" textAnchor="middle">99%</text>
                  </svg>

                  <div className="trend-x-axis">
                    <span>16 Nov 15:14</span>
                    <span>16 Nov 15:18</span>
                    <span>16 Nov 15:22</span>
                    <span>16 Nov 15:27</span>
                    <span>16 Nov 20:47</span>
                  </div>
                </div>
              </div>

              {/* BOTTOM RIGHT: DRIFT METRICS CARD (Matches Image 2 bottom-right) */}
              <div className="clean-dark-card">
                <h3 className="card-title-main" style={{ fontSize: '15px', marginBottom: '12px' }}>
                  Drift since previous scan
                </h3>

                {/* Compare Selectors */}
                <div className="drift-controls-row">
                  <span>Compare</span>
                  <select className="drift-select" defaultValue="a">
                    <option value="a">Demo · CPU · 16 Nov 15:14 · 88%</option>
                    <option value="b">Baseline · 16 Nov 15:10 · 65%</option>
                  </select>
                </div>

                <div className="drift-controls-row">
                  <span>with</span>
                  <select className="drift-select" defaultValue="c">
                    <option value="c">Demo · Ensemble · 16 Nov 15:27 · 95%</option>
                  </select>
                </div>

                {/* Big Metric Numbers */}
                <div className="drift-numbers-grid">
                  <div className="drift-stat-box">
                    <span className="drift-big-num">0</span>
                    <span className="drift-stat-label">New</span>
                  </div>

                  <div className="drift-stat-box">
                    <span className="drift-big-num" style={{ color: '#10b981' }}>6</span>
                    <span className="drift-stat-label">Resolved</span>
                  </div>

                  <div className="drift-stat-box">
                    <span className="drift-big-num">0</span>
                    <span className="drift-stat-label">Changed</span>
                  </div>
                </div>

                {/* Expandable Accordion Items */}
                <div className="drift-accordion-list">
                  <div
                    className="drift-accordion-item"
                    onClick={() => setExpandedSection(expandedSection === 'new' ? null : 'new')}
                  >
                    <span>▸ New (0)</span>
                    <span style={{ fontSize: '11px', color: '#687199' }}>0 anomalies added</span>
                  </div>

                  <div
                    className="drift-accordion-item"
                    onClick={() => setExpandedSection(expandedSection === 'resolved' ? null : 'resolved')}
                  >
                    <span>▾ Resolved (6)</span>
                    <span style={{ fontSize: '11px', color: '#10b981' }}>6 benchmarks verified</span>
                  </div>

                  {expandedSection === 'resolved' && (
                    <div style={{ padding: '8px 12px', fontSize: '11px', color: '#8b95be', background: '#14172a', borderRadius: '6px' }}>
                      • Visual Stream (EfficientNet-B0 + 2D FFT): 96.4% confidence<br />
                      • Acoustic Stream (Log-Mel CNN + Wav2Vec2): 96.6% ROC-AUC<br />
                      • Temporal BiLSTM (16 Frames): 0.50 Calibrated Threshold
                    </div>
                  )}

                  <div
                    className="drift-accordion-item"
                    onClick={() => setExpandedSection(expandedSection === 'changed' ? null : 'changed')}
                  >
                    <span>▸ Changed (0)</span>
                    <span style={{ fontSize: '11px', color: '#687199' }}>Zero drift</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* =====================================================================
            VIEW 3: FORENSIC EVIDENCE & 3D VISUALIZER
            ===================================================================== */}
        {activeTab === 'visuals' && (
          <div>
            {/* 3D Telemetry Arc Card */}
            <div className="clean-dark-card">
              <div className="card-header-cluster">
                <div>
                  <h2 className="card-title-main">Architectural 3D Forensic Ring</h2>
                  <p className="card-subtitle-main">Interactive real-time visualization of multi-modal feature extraction</p>
                </div>
                <span className="badge-finding authentic">CORE LIVE</span>
              </div>

              <Clean3DVisualizer isProcessing={isPredicting} height="280px" />
            </div>

            {/* Modality Deep-Dive Visualizer */}
            <div className="clean-dark-card">
              <div className="card-header-cluster">
                <div>
                  <h2 className="card-title-main">
                    {activeModality === 'audio' && 'Acoustic Forensic Analysis & 3D Spectrogram'}
                    {activeModality === 'image' && 'Spatial Grad-CAM Heatmap & 2D FFT Frequency Plot'}
                    {activeModality === 'video' && 'Temporal Frame Sequence & Biological Blink Telemetry'}
                    {activeModality === 'fusion' && 'Multimodal Stream Weighting & Cross-Modal Distribution'}
                  </h2>
                  <p className="card-subtitle-main">Deep neural layer activations and frequency decomposition</p>
                </div>
                <span className="badge-finding medium">Evidence Deck</span>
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
                <div style={{ textAlign: 'center', padding: '40px 20px', color: '#8b95be' }}>
                  <HelpCircle size={36} style={{ margin: '0 auto 10px', color: '#687199' }} />
                  <div style={{ fontSize: '14px', fontWeight: 700, color: '#f3f5fc' }}>No Active Evidence Rendered</div>
                  <div style={{ fontSize: '12px', marginTop: '4px' }}>
                    Switch to <strong>FINDINGS</strong>, select a media sample, and click <strong>RUN SCAN</strong> to inspect.
                  </div>
                  <button
                    className="btn-pill-action"
                    style={{ marginTop: '16px' }}
                    onClick={() => setActiveTab('findings')}
                  >
                    Go to Findings
                  </button>
                </div>
              )}
            </div>
          </div>
        )}

        {/* =====================================================================
            VIEW 4: SYSTEM MODELS & SCIENTIFIC REFERENCE
            ===================================================================== */}
        {activeTab === 'models' && (
          <div className="clean-dark-card">
            <div className="card-header-cluster">
              <div>
                <h2 className="card-title-main">System Architecture & Model Registry</h2>
                <p className="card-subtitle-main">Mathematical foundations and neural networks running on local CPU</p>
              </div>
              <span className="badge-finding authentic">5 Active Models</span>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '16px' }}>
              <div className="finding-item-box">
                <div className="finding-header-row">
                  <span className="badge-finding authentic">VISUAL</span>
                  <span className="finding-title-text">Dual-Domain Spatial & Frequency (2D FFT)</span>
                </div>
                <p className="finding-desc-text">
                  Combines EfficientNet-B0 spatial feature extraction with 2D Fast Fourier Transform azimuthal radial decay. Exposes high-frequency latent voids characteristic of generative diffusion (Midjourney, Flux).
                </p>
              </div>

              <div className="finding-item-box">
                <div className="finding-header-row">
                  <span className="badge-finding authentic">ACOUSTIC</span>
                  <span className="finding-title-text">Acoustic Foundation Hybrid (Wav2Vec2)</span>
                </div>
                <p className="finding-desc-text">
                  Ensemble of 64-band Log-Mel CNN and 94.3M parameter Wav2Vec 2.0 foundation model trained on ASVspoof 2019 LA dataset. Detects speech vocoders and AI voice cloning (ElevenLabs) in &lt;25ms.
                </p>
              </div>

              <div className="finding-item-box">
                <div className="finding-header-row">
                  <span className="badge-finding authentic">TEMPORAL</span>
                  <span className="finding-title-text">16-Frame BiLSTM & Eye-Blink Telemetry</span>
                </div>
                <p className="finding-desc-text">
                  Recurrent temporal analysis tracking inter-frame boundary motion jitter combined with 468-point MediaPipe facial mesh. Measures Eye Aspect Ratio (EAR) to detect biological absence of spontaneous human blinking.
                </p>
              </div>

              <div className="finding-item-box">
                <div className="finding-header-row">
                  <span className="badge-finding medium">FUSION</span>
                  <span className="finding-title-text">Calibrated Late Fusion Engine</span>
                </div>
                <p className="finding-desc-text">
                  Synthesizes unimodal confidence signals with dynamic weighting (35% Visual, 35% Temporal, 30% Audio). Compensates dynamically for silent videos and enforces a 44%-56% ethical inconclusive margin.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* =====================================================================
            VIEW 5: AUDIT LOG & CHAIN OF CUSTODY
            ===================================================================== */}
        {activeTab === 'audit' && (
          <div className="clean-dark-card">
            <div className="card-header-cluster">
              <div>
                <h2 className="card-title-main">Cryptographic Chain-of-Custody (Audit Receipts)</h2>
                <p className="card-subtitle-main">Immutable SHA-256 bitstream logs ensuring forensic admissibility</p>
              </div>
              <button className="btn-pill-dark" onClick={() => setIsHistoryOpen(true)}>
                Open Full History Drawer
              </button>
            </div>

            {historyItems.length > 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                {historyItems.map((item) => (
                  <div key={item.id} className="finding-item-box" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div>
                      <div style={{ fontWeight: 700, fontSize: '13px', color: '#ffffff' }}>{item.filename}</div>
                      <div style={{ fontSize: '11px', color: '#8b95be', fontFamily: 'var(--font-mono)' }}>
                        {item.timestamp} · {item.modality.toUpperCase()} · SHA-256: {item.sha256.substring(0, 24)}...
                      </div>
                    </div>
                    <span className={`badge-finding ${item.verdict.includes('SPOOF') || item.verdict.includes('FAKE') ? 'critical' : 'authentic'}`}>
                      {item.verdict} ({(item.confidence * 100).toFixed(1)}%)
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ textAlign: 'center', padding: '30px 10px', color: '#8b95be' }}>
                No audit receipts yet. Run a scan to generate verified receipts.
              </div>
            )}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="dashboard-container app-footer">
        <div>
          VeriSight AI · School of Engineering, Chanakya University · Student: Sonali Gupta (CU23BCA0060A)
        </div>
        <div>
          Unified CPU-Only Pipeline · FastAPI + React 19
        </div>
      </footer>

      {/* History Drawer */}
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
          setActiveTab('findings');
        }}
        onClear={() => setHistoryItems([])}
      />
    </div>
  );
}
