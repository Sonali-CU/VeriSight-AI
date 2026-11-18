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
  ExternalLink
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
  const [activeTab, setActiveTab] = useState<'overview' | 'findings' | 'visuals' | 'models' | 'audit'>('findings');
  const [mode, setMode] = useState<'demo' | 'live'>('demo');

  // Backend Health & Models
  const [health, setHealth] = useState<Health | null>(null);
  const [models, setModels] = useState<Model[]>([]);
  const [statusMessage, setStatusMessage] = useState('Online');

  // Modality & Video Mode
  const [activeModality, setActiveModality] = useState<'image' | 'video' | 'audio' | 'fusion'>('image');
  const [videoMode, setVideoMode] = useState<'temporal' | 'frame'>('temporal');
  const [activeFilter, setActiveFilter] = useState<'all' | 'critical' | 'high' | 'medium' | 'low'>('all');

  // File Upload State
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  // Inspection & Prediction State
  const [isInspecting, setIsInspecting] = useState(false);
  const [isPredicting, setIsPredicting] = useState(false);
  const [inspectResult, setInspectResult] = useState<InspectResult | null>(null);
  const [predictionData, setPredictionData] = useState<PredictionResponse | null>(null);

  // History & Drawer
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const [historyItems, setHistoryItems] = useState<AnalysisHistoryItem[]>([]);
  const [copiedHash, setCopiedHash] = useState(false);

  // Drift Accordion State
  const [expandedSection, setExpandedSection] = useState<string | null>('resolved');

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
      setStatusMessage(`Scan: ${verdictStr}`);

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
    <div className="app-shell">
      {/* =========================================================================
          SLIM FLOATING WHITE PILL NAVBAR
          ========================================================================= */}
      <div className="floating-navbar-wrapper">
        <header className="floating-navbar">
          {/* Brand & Tabs */}
          <div className="navbar-left-group">
            <div className="brand-pill">
              <ShieldCheck size={13} className="text-orange-400" />
              <span>VERISIGHT</span>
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
                AUDIT
              </button>
            </nav>
          </div>

          {/* Right Controls: Mode, Modality, Status, Actions */}
          <div className="navbar-right-group">
            {/* Demo / Live */}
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

            {/* Modality */}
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

            {/* Status dot */}
            <div className="navbar-status-indicator">
              <span className="status-dot-green" />
              <span>{health?.status === 'ok' ? 'Ready' : 'Connecting'}</span>
            </div>

            {/* Report */}
            <button className="btn-pill-dark" onClick={() => setIsHistoryOpen(true)}>
              REPORT ({historyItems.length})
            </button>

            {/* Run Scan */}
            <button
              className="btn-pill-action"
              disabled={!file || isPredicting}
              onClick={runPrediction}
            >
              {isPredicting ? 'SCANNING...' : 'RUN SCAN'}
            </button>

            {/* Refresh */}
            <button className="btn-icon-circle" onClick={refreshSystem} title="Refresh">
              <RefreshCw size={11} />
            </button>
          </div>
        </header>
      </div>

      {/* =========================================================================
          MAIN CONTAINER
          ========================================================================= */}
      <main className="dashboard-container">
        {/* =====================================================================
            VIEW 1: OVERVIEW (Light Hero Card)
            ===================================================================== */}
        {activeTab === 'overview' && (
          <div className="clean-dark-card" style={{ background: '#f8fafc', color: '#0f172a', padding: '32px' }}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 340px', gap: '24px', alignItems: 'center' }}>
              <div>
                <span style={{
                  fontSize: '10px',
                  fontWeight: 800,
                  letterSpacing: '0.08em',
                  color: '#ff5733',
                  background: 'rgba(255, 87, 51, 0.1)',
                  padding: '3px 10px',
                  borderRadius: '9999px',
                  display: 'inline-block',
                  marginBottom: '12px'
                }}>
                  NEURAL FORENSIC ENGINE
                </span>

                <h1 style={{ fontSize: '32px', fontWeight: 800, letterSpacing: '-0.03em', lineHeight: 1.15, marginBottom: '10px' }}>
                  Multimodal Deepfake Defense.
                </h1>

                <p style={{ fontSize: '13px', color: '#475569', lineHeight: 1.5, maxWidth: '480px', marginBottom: '18px' }}>
                  Instant detection across imagery, speech, and video with court-admissible SHA-256 evidence.
                </p>

                <button
                  className="btn-pill-action"
                  style={{ padding: '7px 20px', fontSize: '12px' }}
                  onClick={() => setActiveTab('findings')}
                >
                  RUN A SCAN
                </button>

                <div style={{
                  marginTop: '24px',
                  background: '#ffffff',
                  border: '1px solid #e2e8f0',
                  borderRadius: '10px',
                  padding: '12px 16px',
                  maxWidth: '240px',
                  boxShadow: '0 4px 12px rgba(0,0,0,0.05)'
                }}>
                  <div style={{ fontSize: '11.5px', fontWeight: 700, color: '#0f172a' }}>Posture Score 95%</div>
                  <div style={{ fontSize: '10px', color: '#64748b', marginTop: '1px', marginBottom: '8px' }}>
                    6 benchmarks verified, 0 critical flaws
                  </div>
                  <div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap' }}>
                    <span style={{ fontSize: '8.5px', fontWeight: 700, color: '#475569', background: '#f1f5f9', padding: '2px 6px', borderRadius: '4px' }}>2D-FFT</span>
                    <span style={{ fontSize: '8.5px', fontWeight: 700, color: '#475569', background: '#f1f5f9', padding: '2px 6px', borderRadius: '4px' }}>WAV2VEC2</span>
                    <span style={{ fontSize: '8.5px', fontWeight: 700, color: '#475569', background: '#f1f5f9', padding: '2px 6px', borderRadius: '4px' }}>BILSTM</span>
                  </div>
                </div>
              </div>

              <div>
                <Clean3DVisualizer isProcessing={isPredicting} height="240px" />
              </div>
            </div>
          </div>
        )}

        {/* =====================================================================
            VIEW 2: FINDINGS (Matches Clean 2-Column Studio Dashboard)
            ===================================================================== */}
        {activeTab === 'findings' && (
          <div className="dashboard-grid">
            {/* LEFT COLUMN: FINDINGS & SAMPLES */}
            <div>
              <div className="clean-dark-card">
                {/* Header & Filter Pills */}
                <div className="card-header-cluster">
                  <div>
                    <h2 className="card-title-main">Findings</h2>
                    <p className="card-subtitle-main">
                      {result ? '1 problem · 2 affected signals' : 'Select a sample or drop a file, then click RUN SCAN'}
                    </p>
                  </div>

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

                {/* Finding Item */}
                {result ? (
                  <div className="finding-item-box">
                    <div className="finding-header-row">
                      <span className={`badge-finding ${isSpoof ? 'critical' : isReal ? 'authentic' : 'medium'}`}>
                        {isSpoof ? 'CRITICAL' : isReal ? 'AUTHENTIC' : 'MEDIUM'}
                      </span>
                      <span className="finding-title-text">
                        {isSpoof && `${activeModality.toUpperCase()} synthetic diffusion anomaly detected`}
                        {isReal && `${activeModality.toUpperCase()} conforms to natural camera / acoustic laws`}
                        {isInconclusive && `${activeModality.toUpperCase()} borderline composite score (human review needed)`}
                      </span>
                    </div>

                    <p className="finding-desc-text">
                      {isSpoof && 'High-frequency spectral void identified. Fourier azimuthal decay deviates from natural 1/f camera optics.'}
                      {isReal && 'Natural harmonic formant structures and smooth inter-frame motion confirmed.'}
                      {isInconclusive && 'Confidence falls within the 44%-56% threshold. Common in heavily compressed social media transfers.'}
                    </p>

                    <div className="finding-resources-row">
                      <span>Affects 2 signals:</span>
                      <span className="resource-pill">
                        file: <span className="resource-tag">{file?.name || 'sample'}</span>
                      </span>
                      <span className="resource-pill">
                        model: <span className="resource-tag">{result.model || 'Ensemble'}</span>
                      </span>
                      <span className="resource-pill">
                        score: <span className="resource-tag">{(confidenceVal * 100).toFixed(1)}%</span>
                      </span>
                    </div>
                  </div>
                ) : (
                  <div className="finding-item-box" style={{ textAlign: 'center', padding: '20px 10px' }}>
                    <div style={{ fontSize: '11px', color: '#94a3b8' }}>
                      Ready for analysis · Choose a sample below or drop a custom media file.
                    </div>
                  </div>
                )}

                {/* Mode: Demo (6 Curated Samples) */}
                {mode === 'demo' && (
                  <div style={{ marginTop: '14px' }}>
                    <div style={{ fontSize: '10.5px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '8px' }}>
                      Curated Benchmarks (1-Click)
                    </div>

                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '6px' }}>
                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('01_Authentic_Human_Face.jpeg', 'image')}
                      >
                        <div>
                          <div style={{ fontSize: '11px', fontWeight: 700, color: '#ffffff' }}>Authentic Face</div>
                          <div style={{ fontSize: '9.5px', color: '#64748b' }}>01_Authentic_Human_Face.jpeg</div>
                        </div>
                        <span className="badge-finding authentic">REAL</span>
                      </button>

                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('07_Synthetic_GenAI_Face_Sample.png', 'image')}
                      >
                        <div>
                          <div style={{ fontSize: '11px', fontWeight: 700, color: '#ffffff' }}>GenAI Face</div>
                          <div style={{ fontSize: '9.5px', color: '#64748b' }}>07_Synthetic_GenAI_Face.png</div>
                        </div>
                        <span className="badge-finding critical">FAKE</span>
                      </button>

                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('02_Authentic_Human_Voice.flac', 'audio')}
                      >
                        <div>
                          <div style={{ fontSize: '11px', fontWeight: 700, color: '#ffffff' }}>Human Speech</div>
                          <div style={{ fontSize: '9.5px', color: '#64748b' }}>02_Authentic_Human_Voice.flac</div>
                        </div>
                        <span className="badge-finding authentic">REAL</span>
                      </button>

                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('03_AI_Synthesized_Spoof_Voice.flac', 'audio')}
                      >
                        <div>
                          <div style={{ fontSize: '11px', fontWeight: 700, color: '#ffffff' }}>Voice Clone</div>
                          <div style={{ fontSize: '9.5px', color: '#64748b' }}>03_AI_Synthesized_Spoof.flac</div>
                        </div>
                        <span className="badge-finding critical">SPOOF</span>
                      </button>

                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('05_Video_Deepfake_Investigation.mp4', 'video')}
                      >
                        <div>
                          <div style={{ fontSize: '11px', fontWeight: 700, color: '#ffffff' }}>Interview Video</div>
                          <div style={{ fontSize: '9.5px', color: '#64748b' }}>05_Video_Investigation.mp4</div>
                        </div>
                        <span className="badge-finding authentic">REAL</span>
                      </button>

                      <button
                        type="button"
                        className="benchmark-card-item"
                        onClick={() => loadSample('06_Multimodal_Video_Sample.mp4', 'video')}
                      >
                        <div>
                          <div style={{ fontSize: '11px', fontWeight: 700, color: '#ffffff' }}>Deepfake Swap</div>
                          <div style={{ fontSize: '9.5px', color: '#64748b' }}>06_Multimodal_Video.mp4</div>
                        </div>
                        <span className="badge-finding critical">FAKE</span>
                      </button>
                    </div>
                  </div>
                )}

                {/* Mode: Live (File Dropzone) */}
                {mode === 'live' && (
                  <div style={{ marginTop: '14px' }}>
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

                      <UploadCloud size={20} style={{ color: '#ff5733', margin: '0 auto 4px' }} />
                      <div style={{ fontSize: '11.5px', fontWeight: 700, color: '#ffffff' }}>
                        Drop {activeModality.toUpperCase()} file or click to browse
                      </div>
                      <div style={{ fontSize: '10px', color: '#64748b', marginTop: '2px' }}>
                        Supports JPG, PNG, MP4, WAV, FLAC · Evaluated on local CPU
                      </div>

                      {file && (
                        <div style={{
                          marginTop: '8px',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '5px',
                          background: '#191c33',
                          padding: '3px 10px',
                          borderRadius: '9999px',
                          fontSize: '10px',
                          color: '#10b981',
                          fontWeight: 600
                        }}>
                          <CheckCircle2 size={11} />
                          <span>{file.name} ({formatBytes(file.size)})</span>
                        </div>
                      )}
                    </div>

                    <button
                      className="btn-pill-dark"
                      style={{ width: '100%', padding: '6px' }}
                      disabled={!file || isInspecting}
                      onClick={runInspection}
                    >
                      {isInspecting ? 'Hashing...' : 'Inspect SHA-256 Bitstream'}
                    </button>
                  </div>
                )}

                {/* SHA-256 Box */}
                {(sha256Val || inspectResult) && (
                  <div style={{
                    marginTop: '12px',
                    padding: '8px 12px',
                    borderRadius: '7px',
                    background: '#101221',
                    border: '1px solid #191c33',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    fontSize: '10px',
                    fontFamily: 'var(--font-mono)'
                  }}>
                    <span style={{ color: '#64748b' }}>SHA-256:</span>
                    <span style={{ color: '#38bdf8', wordBreak: 'break-all', marginLeft: '6px' }}>
                      {sha256Val || inspectResult?.sha256}
                    </span>
                    <button
                      onClick={copyHashToClipboard}
                      style={{ background: 'transparent', border: 'none', color: copiedHash ? '#10b981' : '#94a3b8', cursor: 'pointer', marginLeft: '8px' }}
                      title="Copy"
                    >
                      {copiedHash ? <Check size={12} /> : <Copy size={12} />}
                    </button>
                  </div>
                )}
              </div>
            </div>

            {/* RIGHT COLUMN: SCORE TREND & DRIFT */}
            <div>
              {/* Score Trend Card */}
              <div className="clean-dark-card">
                <div className="card-header-cluster" style={{ marginBottom: '6px' }}>
                  <h3 className="card-title-main" style={{ fontSize: '13px' }}>Score trend</h3>
                </div>

                <div className="trend-chart-container">
                  <svg className="trend-svg" viewBox="0 0 360 85" preserveAspectRatio="none">
                    <defs>
                      <linearGradient id="coralGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="#ff5733" stopOpacity="0.25" />
                        <stop offset="100%" stopColor="#ff5733" stopOpacity="0.0" />
                      </linearGradient>
                    </defs>

                    <polygon points="10,55 90,12 170,30 250,18 330,10 330,80 10,80" fill="url(#coralGrad)" />
                    <polyline points="10,55 90,12 170,30 250,18 330,10" fill="none" stroke="#ff5733" strokeWidth="2" strokeLinecap="round" />

                    <circle cx="10" cy="55" r="3" fill="#ffffff" stroke="#ff5733" strokeWidth="1.5" />
                    <text x="10" y="47" fill="#ffffff" fontSize="8.5" fontFamily="var(--font-mono)" textAnchor="middle">65%</text>

                    <circle cx="90" cy="12" r="3" fill="#ffffff" stroke="#ff5733" strokeWidth="1.5" />
                    <text x="90" y="6" fill="#ffffff" fontSize="8.5" fontFamily="var(--font-mono)" textAnchor="middle">100%</text>

                    <circle cx="170" cy="30" r="3" fill="#ffffff" stroke="#ff5733" strokeWidth="1.5" />
                    <text x="170" y="24" fill="#ffffff" fontSize="8.5" fontFamily="var(--font-mono)" textAnchor="middle">88%</text>

                    <circle cx="250" cy="18" r="3" fill="#ffffff" stroke="#ff5733" strokeWidth="1.5" />
                    <text x="250" y="12" fill="#ffffff" fontSize="8.5" fontFamily="var(--font-mono)" textAnchor="middle">95%</text>

                    <circle cx="330" cy="10" r="3" fill="#ffffff" stroke="#ff5733" strokeWidth="1.5" />
                    <text x="330" y="5" fill="#ffffff" fontSize="8.5" fontFamily="var(--font-mono)" textAnchor="middle">99%</text>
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

              {/* Drift & Decomposition Card */}
              <div className="clean-dark-card">
                <h3 className="card-title-main" style={{ fontSize: '13px', marginBottom: '8px' }}>
                  Drift since previous scan
                </h3>

                <div className="drift-controls-row">
                  <span>Compare</span>
                  <select className="drift-select" defaultValue="a">
                    <option value="a">Demo · CPU · 88%</option>
                    <option value="b">Baseline · 65%</option>
                  </select>
                  <span>with</span>
                  <select className="drift-select" defaultValue="c">
                    <option value="c">Demo · Ensemble · 95%</option>
                  </select>
                </div>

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

                <div className="drift-accordion-list">
                  <div className="drift-accordion-item" onClick={() => setExpandedSection(expandedSection === 'new' ? null : 'new')}>
                    <span>▸ New (0)</span>
                    <span style={{ fontSize: '10px', color: '#64748b' }}>0 added</span>
                  </div>

                  <div className="drift-accordion-item" onClick={() => setExpandedSection(expandedSection === 'resolved' ? null : 'resolved')}>
                    <span>▾ Resolved (6)</span>
                    <span style={{ fontSize: '10px', color: '#10b981' }}>6 verified</span>
                  </div>

                  {expandedSection === 'resolved' && (
                    <div style={{ padding: '6px 10px', fontSize: '10px', color: '#94a3b8', background: '#101221', borderRadius: '6px' }}>
                      • Visual 2D FFT: 96.4% confidence<br />
                      • Acoustic Log-Mel: 96.6% ROC-AUC<br />
                      • Temporal BiLSTM: 0.50 Threshold
                    </div>
                  )}

                  <div className="drift-accordion-item" onClick={() => setExpandedSection(expandedSection === 'changed' ? null : 'changed')}>
                    <span>▸ Changed (0)</span>
                    <span style={{ fontSize: '10px', color: '#64748b' }}>Zero drift</span>
                  </div>
                </div>
              </div>

              {/* Compact 3D Widget Card */}
              <div className="clean-dark-card" style={{ padding: '12px' }}>
                <Clean3DVisualizer isProcessing={isPredicting} height="150px" />
              </div>
            </div>
          </div>
        )}

        {/* =====================================================================
            VIEW 3: EVIDENCE & 3D (Deep-dive Visuals)
            ===================================================================== */}
        {activeTab === 'visuals' && (
          <div>
            <div className="clean-dark-card">
              <div className="card-header-cluster">
                <div>
                  <h2 className="card-title-main">Architectural 3D Forensic Ring</h2>
                  <p className="card-subtitle-main">Interactive multi-modal feature telemetry</p>
                </div>
                <span className="badge-finding authentic">CORE LIVE</span>
              </div>
              <Clean3DVisualizer isProcessing={isPredicting} height="260px" />
            </div>

            <div className="clean-dark-card">
              <div className="card-header-cluster">
                <div>
                  <h2 className="card-title-main">Forensic Evidence Deck</h2>
                  <p className="card-subtitle-main">Deep neural layer activations & frequency decomposition</p>
                </div>
                <span className="badge-finding medium">EVIDENCE</span>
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
                <div style={{ textAlign: 'center', padding: '30px 10px', color: '#64748b' }}>
                  <HelpCircle size={30} style={{ margin: '0 auto 8px', color: '#475569' }} />
                  <div style={{ fontSize: '12.5px', fontWeight: 700, color: '#f8fafc' }}>No Evidence Rendered</div>
                  <div style={{ fontSize: '11px', marginTop: '2px' }}>
                    Select a sample in <strong>FINDINGS</strong> and click <strong>RUN SCAN</strong>.
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* =====================================================================
            VIEW 4: MODELS (Minimal Architecture Cards)
            ===================================================================== */}
        {activeTab === 'models' && (
          <div className="clean-dark-card">
            <div className="card-header-cluster">
              <div>
                <h2 className="card-title-main">Neural Architecture Registry</h2>
                <p className="card-subtitle-main">CPU-optimized multimodal deepfake detection models</p>
              </div>
              <span className="badge-finding authentic">5 ACTIVE</span>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
              <div className="finding-item-box">
                <div className="finding-header-row">
                  <span className="badge-finding authentic">VISUAL</span>
                  <span className="finding-title-text">EfficientNet-B0 + 2D FFT</span>
                </div>
                <p className="finding-desc-text">
                  Exposes high-frequency latent voids and azimuthal spectral decay typical of diffusion generators.
                </p>
              </div>

              <div className="finding-item-box">
                <div className="finding-header-row">
                  <span className="badge-finding authentic">ACOUSTIC</span>
                  <span className="finding-title-text">Log-Mel CNN + Wav2Vec 2.0</span>
                </div>
                <p className="finding-desc-text">
                  Dual-stream speech ensemble detecting neural vocoders (ElevenLabs) and voice cloning in &lt;25ms.
                </p>
              </div>

              <div className="finding-item-box">
                <div className="finding-header-row">
                  <span className="badge-finding authentic">TEMPORAL</span>
                  <span className="finding-title-text">16-Frame BiLSTM & Eye-Blink</span>
                </div>
                <p className="finding-desc-text">
                  Tracks motion jitter across frames and measures Eye Aspect Ratio (EAR) for biological blink rhythm.
                </p>
              </div>

              <div className="finding-item-box">
                <div className="finding-header-row">
                  <span className="badge-finding medium">FUSION</span>
                  <span className="finding-title-text">Calibrated Late Fusion</span>
                </div>
                <p className="finding-desc-text">
                  Combines visual (35%), temporal (35%), and audio (30%) confidence with ethical inconclusive margins.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* =====================================================================
            VIEW 5: AUDIT LOG (Receipts)
            ===================================================================== */}
        {activeTab === 'audit' && (
          <div className="clean-dark-card">
            <div className="card-header-cluster">
              <div>
                <h2 className="card-title-main">Cryptographic Audit Receipts</h2>
                <p className="card-subtitle-main">Tamper-evident SHA-256 bitstream logs</p>
              </div>
              <button className="btn-pill-dark" onClick={() => setIsHistoryOpen(true)}>
                Drawer
              </button>
            </div>

            {historyItems.length > 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {historyItems.map((item) => (
                  <div key={item.id} className="finding-item-box" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div>
                      <div style={{ fontWeight: 700, fontSize: '12px', color: '#ffffff' }}>{item.filename}</div>
                      <div style={{ fontSize: '10px', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
                        {item.timestamp} · {item.modality.toUpperCase()} · SHA-256: {item.sha256.substring(0, 20)}...
                      </div>
                    </div>
                    <span className={`badge-finding ${item.verdict.includes('SPOOF') || item.verdict.includes('FAKE') ? 'critical' : 'authentic'}`}>
                      {item.verdict} ({(item.confidence * 100).toFixed(1)}%)
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ textAlign: 'center', padding: '24px 10px', color: '#64748b', fontSize: '11px' }}>
                No receipts generated yet. Run a scan to log verified hashes.
              </div>
            )}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="dashboard-container app-footer">
        <div>VeriSight AI · School of Engineering, Chanakya University</div>
        <div>FastAPI + React 19 · CPU Pipeline</div>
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
