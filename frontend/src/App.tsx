import React, { useState, useEffect, useCallback, useRef } from 'react';
import {
  Eye,
  Upload,
  Image as ImageIcon,
  Volume2,
  Video,
  Layers,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  BarChart3,
  Cpu,
  Lock,
  RefreshCw,
  Play,
  FileCheck2,
  Info,
  ShieldCheck,
  Activity,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';

import HolographicGlobe from './components/3d/HolographicGlobe';
import VerdictBanner from './components/VerdictBanner';
import DualEvidenceSection from './components/DualEvidenceSection';
import ImageForensicView from './components/ImageForensicView';
import AudioForensicView from './components/AudioForensicView';
import VideoForensicView from './components/VideoForensicView';
import MultimodalFusionView from './components/MultimodalFusionView';
import EvidencePanel from './components/EvidencePanel';
import {
  Modality,
  PredictionResponse,
  SystemOverview,
  EvalBankItem,
  EvalModalityResult,
  AnalysisHistoryItem,
} from './types';

const API_BASE = '';

type ActiveTab = 'overview' | Modality | 'evaluation' | 'how-it-works';

type QuickDemoItem = {
  label: string;
  filename: string;
  tag: 'REAL' | 'FAKE' | 'AI';
  desc: string;
};

type TabMediaState = {
  selectedFile: File | null;
  previewUrl: string | null;
  fileSha256: string;
  activeSampleName: string;
  isAnalyzing: boolean;
  errorMsg: string | null;
  predictionData: PredictionResponse | null;
};

const EMPTY_TAB_MEDIA: TabMediaState = {
  selectedFile: null,
  previewUrl: null,
  fileSha256: '',
  activeSampleName: '',
  isAnalyzing: false,
  errorMsg: null,
  predictionData: null,
};

const INITIAL_MEDIA_STATES: Record<Modality, TabMediaState> = {
  image: { ...EMPTY_TAB_MEDIA },
  audio: { ...EMPTY_TAB_MEDIA },
  video: { ...EMPTY_TAB_MEDIA },
  fusion: { ...EMPTY_TAB_MEDIA },
};

const QUICK_DEMOS: Record<Modality, QuickDemoItem[]> = {
  image: [
    { label: 'Real Portrait', filename: '01_Authentic_Human_Face.jpeg', tag: 'REAL', desc: 'Unaltered camera portrait' },
    { label: 'GenAI Render', filename: '07_ChatGPT_AI_Render.png', tag: 'AI', desc: 'Diffusion image render' },
    { label: 'Synthetic Portrait', filename: 'AI_InstaInfluencer.png', tag: 'AI', desc: 'High-detail AI render' },
  ],
  audio: [
    { label: 'Authentic Speech', filename: '02_Authentic_Human_Voice.flac', tag: 'REAL', desc: 'Natural human recording' },
    { label: 'Cloned Voice', filename: '03_AI_Synthesized_Spoof_Voice.flac', tag: 'FAKE', desc: 'Synthetic speech vocoder' },
  ],
  video: [
    { label: 'Real Interview', filename: '05_Video_Deepfake_Investigation.mp4', tag: 'REAL', desc: 'Genuine video stream' },
    { label: 'Deepfake Swap', filename: '06_Multimodal_Video_Sample.mp4', tag: 'FAKE', desc: 'Manipulated clip' },
    { label: 'Generative AI Clip', filename: '08_Midjourney_AI_Video.mp4', tag: 'AI', desc: 'Synthetic video generation' },
  ],
  fusion: [
    { label: 'Real Audio+Video', filename: '05_Video_Deepfake_Investigation.mp4', tag: 'REAL', desc: 'Authentic synced recording' },
    { label: 'Manipulated AV Clip', filename: '06_Multimodal_Video_Sample.mp4', tag: 'FAKE', desc: 'Multimodal deepfake check' },
  ],
};

const MODALITY_CHANNEL_META: Record<
  Modality,
  { title: string; subtitle: string; channelLabel: string; accept: string }
> = {
  image: {
    title: 'Image Authenticity & GenAI Verification',
    subtitle: 'Inspects optical frequency attenuation, camera noise residuals, and facial boundary cues with side-by-side Real vs. Fake technical proof.',
    channelLabel: 'Image Spatial & Frequency Channel',
    accept: 'image/*',
  },
  audio: {
    title: 'Voice & Audio Anti-Spoofing Inspection',
    subtitle: 'Audits acoustic harmonics, spectral roll-off, and frame transitions with interactive 2D/3D acoustic topography and dual technical proof.',
    channelLabel: 'Audio Harmonic & Waveform Channel',
    accept: 'audio/*,.flac,.wav,.mp3',
  },
  video: {
    title: 'Video Sequence & Temporal Consistency Scan',
    subtitle: 'Analyzes consecutive frame transitions, eye-blink dynamics, and spatial textures across 16 sampled timestamps.',
    channelLabel: 'Video Sequence & Spatial Channel',
    accept: 'video/*,.mp4,.avi,.mov',
  },
  fusion: {
    title: 'Multimodal Audio + Video Late Fusion',
    subtitle: 'Combines visual appearance, temporal motion continuity, and voice forensics—automatically adapting weights on silent clips.',
    channelLabel: 'Multimodal Audio-Visual Fusion Channel',
    accept: 'video/*,.mp4,.avi,.mov',
  },
};

const TABS: { id: ActiveTab; label: string }[] = [
  { id: 'overview', label: 'Overview' },
  { id: 'image', label: 'Image' },
  { id: 'audio', label: 'Audio' },
  { id: 'video', label: 'Video' },
  { id: 'fusion', label: 'Fusion' },
  { id: 'evaluation', label: '10v10 Eval' },
  { id: 'how-it-works', label: 'How It Works' },
];

export default function App() {
  const [activeTab, setActiveTab] = useState<ActiveTab>('overview');
  const [engineOnline, setEngineOnline] = useState(false);
  const [systemOverview, setSystemOverview] = useState<SystemOverview | null>(null);
  const [evalBank, setEvalBank] = useState<Record<string, EvalBankItem[]>>({});

  // Isolated state per modality tab so switching tabs preserves loaded proof
  const [tabStates, setTabStates] = useState<Record<Modality, TabMediaState>>(INITIAL_MEDIA_STATES);
  const [videoMode, setVideoMode] = useState<'temporal' | 'frame'>('temporal');
  const [isDragging, setIsDragging] = useState(false);
  const [showEvalDrawer, setShowEvalDrawer] = useState(false);

  // Evaluation & Session History
  const [evalTab, setEvalTab] = useState<Modality>('image');
  const [isRunningBatch, setIsRunningBatch] = useState(false);
  const [batchError, setBatchError] = useState<string | null>(null);
  const [history, setHistory] = useState<AnalysisHistoryItem[]>([]);

  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const previewUrlsRef = useRef<Record<Modality, string | null>>({
    image: null,
    audio: null,
    video: null,
    fusion: null,
  });

  const switchTab = useCallback((nextTab: ActiveTab) => {
    setActiveTab(nextTab);
    setShowEvalDrawer(false);
    setIsDragging(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, []);

  const updateModalityState = useCallback(
    (modality: Modality, patch: Partial<TabMediaState>) => {
      setTabStates((prev) => ({
        ...prev,
        [modality]: { ...prev[modality], ...patch },
      }));
    },
    []
  );

  const loadSystemData = useCallback(async () => {
    try {
      const [healthRes, overviewRes, bankRes] = await Promise.all([
        fetch(`${API_BASE}/health`),
        fetch(`${API_BASE}/api/v1/system/overview`),
        fetch(`${API_BASE}/api/v1/eval/bank`),
      ]);

      setEngineOnline(healthRes.ok);

      if (overviewRes.ok) {
        const overviewJson: SystemOverview = await overviewRes.json();
        setSystemOverview(overviewJson);
      }
      if (bankRes.ok) {
        const bankJson = await bankRes.json();
        const normalized = bankJson?.bank || bankJson?.modalities || bankJson || {};
        setEvalBank(normalized);
        if (bankJson?.results?.modalities) {
          setSystemOverview((prev) =>
            prev
              ? {
                  ...prev,
                  eval_bank_summary: prev.eval_bank_summary?.modalities
                    ? prev.eval_bank_summary
                    : bankJson.results,
                }
              : prev
          );
        }
      }
    } catch (err) {
      setEngineOnline(false);
      console.error('Failed to connect to verification backend:', err);
    }
  }, []);

  useEffect(() => {
    loadSystemData();
    return () => {
      Object.values(previewUrlsRef.current).forEach((url) => {
        if (url) URL.revokeObjectURL(url);
      });
    };
  }, [loadSystemData]);

  const computeSha256Hint = async (file: File): Promise<string> => {
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await fetch(`${API_BASE}/api/v1/inspect`, {
        method: 'POST',
        body: formData,
      });
      if (res.ok) {
        const info = await res.json();
        return info.sha256 || '';
      }
    } catch {
      if (window.crypto?.subtle) {
        const buf = await file.arrayBuffer();
        const digest = await window.crypto.subtle.digest('SHA-256', buf);
        return Array.from(new Uint8Array(digest))
          .map((b) => b.toString(16).padStart(2, '0'))
          .join('');
      }
    }
    return '';
  };

  const prepareFileForModality = useCallback(
    async (modality: Modality, file: File, sampleTag?: string): Promise<string> => {
      const oldUrl = previewUrlsRef.current[modality];
      if (oldUrl) URL.revokeObjectURL(oldUrl);
      const nextUrl = URL.createObjectURL(file);
      previewUrlsRef.current[modality] = nextUrl;

      updateModalityState(modality, {
        selectedFile: file,
        activeSampleName: sampleTag || file.name,
        previewUrl: nextUrl,
        predictionData: null,
        errorMsg: null,
        fileSha256: '',
      });

      const sha = await computeSha256Hint(file);
      if (sha) {
        updateModalityState(modality, { fileSha256: sha });
      }
      return sha;
    },
    [updateModalityState]
  );

  const executePrediction = useCallback(
    async (
      fileToScan: File,
      modality: Modality,
      vMode: 'temporal' | 'frame',
      shaHint: string = ''
    ) => {
      updateModalityState(modality, { isAnalyzing: true, errorMsg: null });

      try {
        const formData = new FormData();
        formData.append('file', fileToScan);

        let endpoint = `${API_BASE}/api/v1/predict/${modality}`;
        if (modality === 'video' && vMode === 'temporal') {
          endpoint = `${API_BASE}/api/v1/predict/video/temporal`;
        }

        const res = await fetch(endpoint, {
          method: 'POST',
          body: formData,
        });

        if (!res.ok) {
          const errPayload = await res.json().catch(() => ({}));
          throw new Error(errPayload.detail || `Server responded with status ${res.status}`);
        }

        const data: PredictionResponse = await res.json();
        updateModalityState(modality, { predictionData: data });

        const r = data.result;
        const resolvedVerdict = (r.verdict ||
          (r.prediction?.toUpperCase().includes('REAL') ? 'REAL-LIKE' : 'SPOOF-LIKE')) as
          | 'REAL-LIKE'
          | 'SPOOF-LIKE'
          | 'INCONCLUSIVE';
        const resolvedSpoof =
          r.composite_spoof_probability ?? r.spoof_probability ?? r.fake_probability ?? 0;
        const resolvedConf = r.confidence ?? Math.max(resolvedSpoof, 1 - resolvedSpoof);
        const resolvedSha = r.sha256 || shaHint || 'verified-session';

        setHistory((prev) => [
          {
            id: `${Date.now()}-${fileToScan.name}`,
            timestamp: new Date().toLocaleTimeString(),
            filename: fileToScan.name,
            modality,
            verdict: resolvedVerdict,
            confidence: resolvedConf,
            spoofProbability: resolvedSpoof,
            sha256: resolvedSha,
            fileSize: fileToScan.size,
            result: r,
          },
          ...prev.slice(0, 14),
        ]);
      } catch (err: any) {
        updateModalityState(modality, {
          errorMsg: err.message || 'Forensic scan failed. Please verify the file format.',
        });
      } finally {
        updateModalityState(modality, { isAnalyzing: false });
      }
    },
    [updateModalityState]
  );

  const isModalityTab =
    activeTab === 'image' ||
    activeTab === 'audio' ||
    activeTab === 'video' ||
    activeTab === 'fusion';
  const currentModality: Modality = isModalityTab ? activeTab : 'image';
  const currentTabState = tabStates[currentModality];

  const handleLoadQuickDemo = async (modality: Modality, demo: QuickDemoItem) => {
    setShowEvalDrawer(false);
    updateModalityState(modality, { errorMsg: null });
    try {
      const res = await fetch(`${API_BASE}/api/v1/samples/${encodeURIComponent(demo.filename)}`);
      if (!res.ok) throw new Error(`Could not load demo sample ${demo.filename}`);
      const blob = await res.blob();
      const file = new File([blob], demo.filename, {
        type: blob.type || 'application/octet-stream',
      });
      const sha = await prepareFileForModality(modality, file, `${demo.label} (${demo.filename})`);
      await executePrediction(file, modality, videoMode, sha);
    } catch (err: any) {
      updateModalityState(modality, { errorMsg: err.message || 'Failed to fetch demo file' });
    }
  };

  const handleLoadEvalSample = async (
    modality: Modality,
    filename: string,
    autoRun: boolean = true
  ) => {
    switchTab(modality);
    updateModalityState(modality, { errorMsg: null });
    try {
      const res = await fetch(
        `${API_BASE}/api/v1/eval/sample/${modality}/${encodeURIComponent(filename)}`
      );
      if (!res.ok) throw new Error(`Failed to fetch evaluation sample ${filename}`);
      const blob = await res.blob();
      const file = new File([blob], filename, {
        type: blob.type || 'application/octet-stream',
      });
      const sha = await prepareFileForModality(modality, file, `Eval Bank · ${filename}`);
      if (autoRun) {
        await executePrediction(file, modality, videoMode, sha);
      }
    } catch (err: any) {
      updateModalityState(modality, {
        errorMsg: err.message || 'Could not load held-out evaluation file',
      });
    }
  };

  const handleRunLiveBatch = async (modality: Modality) => {
    setIsRunningBatch(true);
    setBatchError(null);
    try {
      const res = await fetch(`${API_BASE}/api/v1/eval/run-batch?modality=${modality}`, {
        method: 'POST',
      });
      if (!res.ok) {
        const errPayload = await res.json().catch(() => ({}));
        throw new Error(errPayload.detail || 'Batch evaluation failed');
      }
      const batchResult: EvalModalityResult = await res.json();
      setSystemOverview((prev) => {
        if (!prev) return prev;
        return {
          ...prev,
          eval_bank_summary: {
            ...prev.eval_bank_summary,
            generated_at: new Date().toLocaleString(),
            modalities: {
              ...(prev.eval_bank_summary?.modalities || {}),
              [modality]: batchResult,
            },
          },
        };
      });
    } catch (err: any) {
      setBatchError(err.message || 'Could not execute batch evaluation');
    } finally {
      setIsRunningBatch(false);
    }
  };

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped && isModalityTab) {
      await prepareFileForModality(currentModality, dropped);
    }
  };

  const handleFileInput = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file && isModalityTab) {
      await prepareFileForModality(currentModality, file);
    }
  };

  // Derive active tab prediction metadata safely
  const result = currentTabState.predictionData?.result;
  const resolvedVerdict = result
    ? result.verdict ||
      (result.prediction?.toUpperCase().includes('REAL') ? 'REAL-LIKE' : 'SPOOF-LIKE')
    : null;
  const resolvedSpoof = result
    ? result.composite_spoof_probability ?? result.spoof_probability ?? result.fake_probability ?? 0
    : 0;
  const resolvedReal = result
    ? result.composite_real_probability ?? result.real_probability ?? Math.max(0, 1 - resolvedSpoof)
    : 0;
  const resolvedConfidence = result ? result.confidence ?? Math.max(resolvedSpoof, resolvedReal) : 0;

  const activeBankSamples = evalBank[currentModality] || [];
  const evalModalitiesSummary = systemOverview?.eval_bank_summary?.modalities || {};
  const activeEvalSummary = evalModalitiesSummary[evalTab];
  const activeEvalBankList = evalBank[evalTab] || [];
  const realBankSamples = activeEvalBankList.filter((item) => item.ground_truth === 'REAL');
  const fakeBankSamples = activeEvalBankList.filter((item) => item.ground_truth === 'FAKE');

  return (
    <div className="laptop-shell">
      {/* Docked Multi-Tab Header */}
      <header className="laptop-header">
        <div
          className="header-brand-cluster"
          onClick={() => switchTab('overview')}
          role="button"
          tabIndex={0}
          style={{ cursor: 'pointer' }}
        >
          <div className="brand-eye-icon">
            <Eye size={20} className="text-cyan" />
          </div>
          <div className="brand-title-box">
            <div className="brand-title">VERISIGHT AI</div>
            <span className="brand-badge">MULTIMODAL MEDIA AUTHENTICITY PLATFORM</span>
          </div>
        </div>

        <nav className="laptop-nav" role="tablist" aria-label="Primary Application Tabs">
          {TABS.map((tab) => (
            <button
              key={tab.id}
              role="tab"
              aria-selected={activeTab === tab.id}
              className={`nav-tab-btn ${activeTab === tab.id ? 'active' : ''}`}
              onClick={() => switchTab(tab.id)}
            >
              {tab.label}
            </button>
          ))}
        </nav>

        <div className="header-right-tools">
          <div className="status-chip" title="Local Verification Engine Status">
            <span
              className={`status-dot-pulse ${engineOnline ? '' : 'offline'}`}
              style={!engineOnline ? { background: '#f59e0b' } : undefined}
            />
            <span>{engineOnline ? 'Engine Online' : 'Connecting...'}</span>
          </div>
        </div>
      </header>

      <main className="laptop-container tab-stage-container">
        {/* ================================================================
            TAB 1: OVERVIEW (HERO + 3D GLOBE + CONCISE PILLARS — ZERO CLUTTER)
           ================================================================ */}
        {activeTab === 'overview' && (
          <section className="tab-view-panel">
            <div className="hero-compact-banner">
              <div>
                <div className="hero-tag">
                  <ShieldCheck size={13} />
                  <span>TRANSPARENT FORENSIC AUTHENTICATION</span>
                </div>
                <h1 className="hero-headline">
                  See Beyond <span className="text-cyan">the Fake</span>
                </h1>
                <p className="hero-subtext">
                  Inspect images, voice recordings, video sequences, or combined audio-visual clips
                  in dedicated tabs. VeriSight weighs both{' '}
                  <strong>authentic physical signals</strong> and{' '}
                  <strong>synthetic manipulation indicators</strong> side by side, then explains the
                  verdict in everyday language pointing straight to measured proof.
                </p>

                <div className="hero-cta-row">
                  <button className="btn-compact-primary" onClick={() => switchTab('image')}>
                    <Sparkles size={16} />
                    <span>Open Image Lab</span>
                  </button>
                  <button
                    className="btn-compact-secondary"
                    onClick={() => switchTab('evaluation')}
                  >
                    <BarChart3 size={15} />
                    <span>10 Real vs. 10 Fake Benchmark</span>
                  </button>
                </div>
              </div>

              <HolographicGlobe
                onSelectModality={(mod) => switchTab(mod)}
                onExploreTech={() => switchTab('how-it-works')}
              />
            </div>

            <div className="overview-pillars-grid">
              <div className="overview-pillar-card">
                <div className="pillar-title-row">
                  <CheckCircle2 size={17} className="text-lime" />
                  <h3>Balanced Dual Proof First</h3>
                </div>
                <p>
                  Every scan displays quantitative authenticity evidence on the left and anomaly
                  measurements on the right before summarizing how the decision was reached.
                </p>
              </div>
              <div className="overview-pillar-card">
                <div className="pillar-title-row">
                  <Info size={17} className="text-cyan" />
                  <h3>Plain-English Audit Trail</h3>
                </div>
                <p>
                  Technical signal ratios are translated automatically into readable conclusions
                  paired with heatmaps, 3D voice spectrograms, or frame timelines.
                </p>
              </div>
              <div className="overview-pillar-card">
                <div className="pillar-title-row">
                  <Lock size={17} className="text-magenta" />
                  <h3>100% Local &amp; SHA-256 Sealed</h3>
                </div>
                <p>
                  Media never leaves your workstation. Every verified file receives a cryptographic
                  digest and exportable JSON audit dossier.
                </p>
              </div>
            </div>
          </section>
        )}

        {/* ================================================================
            TABS 2–5: DEDICATED FULL-WIDTH MODALITY LABS (IMAGE/AUDIO/VIDEO/FUSION)
           ================================================================ */}
        {isModalityTab && (
          <section className="tab-view-panel">
            {/* Compact Modality Header */}
            <div className="tab-header-row">
              <div>
                <div className="section-kicker">
                  {currentModality === 'image' && <ImageIcon size={13} />}
                  {currentModality === 'audio' && <Volume2 size={13} />}
                  {currentModality === 'video' && <Video size={13} />}
                  {currentModality === 'fusion' && <Layers size={13} />}
                  <span>{currentModality.toUpperCase()} FORENSIC WORKBENCH</span>
                </div>
                <h2 className="section-title">{MODALITY_CHANNEL_META[currentModality].title}</h2>
                <p className="section-desc">{MODALITY_CHANNEL_META[currentModality].subtitle}</p>
              </div>

              {currentModality === 'video' && (
                <div className="view-toggle-pills">
                  <button
                    className={`pill-btn ${videoMode === 'temporal' ? 'active' : ''}`}
                    onClick={() => {
                      setVideoMode('temporal');
                      updateModalityState('video', { predictionData: null });
                    }}
                  >
                    16-Frame Motion Continuity
                  </button>
                  <button
                    className={`pill-btn ${videoMode === 'frame' ? 'active' : ''}`}
                    onClick={() => {
                      setVideoMode('frame');
                      updateModalityState('video', { predictionData: null });
                    }}
                  >
                    8-Frame Key-Frame Scan
                  </button>
                </div>
              )}
            </div>

            {/* Full-Width Top Control Bar (Prevents empty left half-page!) */}
            <div className="tab-control-deck">
              <div className="tab-control-grid">
                {/* Upload + Selected Action */}
                <div className="tab-upload-col">
                  <div
                    className={`laptop-dropzone dropzone-slim ${isDragging ? 'dragging' : ''}`}
                    onDragOver={(e) => {
                      e.preventDefault();
                      setIsDragging(true);
                    }}
                    onDragLeave={() => setIsDragging(false)}
                    onDrop={handleDrop}
                    onClick={() => fileInputRef.current?.click()}
                    role="button"
                    tabIndex={0}
                  >
                    <input
                      ref={fileInputRef}
                      type="file"
                      accept={MODALITY_CHANNEL_META[currentModality].accept}
                      style={{ display: 'none' }}
                      onChange={handleFileInput}
                    />
                    <Upload size={22} className="text-cyan" style={{ flexShrink: 0 }} />
                    <div style={{ textAlign: 'left', minWidth: 0 }}>
                      <div className="dropzone-prompt">
                        {currentTabState.selectedFile
                          ? currentTabState.activeSampleName || currentTabState.selectedFile.name
                          : `Drop ${currentModality} file here or click to upload`}
                      </div>
                      <div className="dropzone-hint">
                        {currentTabState.selectedFile
                          ? `${(currentTabState.selectedFile.size / 1024).toFixed(1)} KB${
                              currentTabState.fileSha256
                                ? ` · SHA-256 ${currentTabState.fileSha256.slice(0, 12)}...`
                                : ''
                            }`
                          : 'Processed locally with automatic SHA-256 checksum'}
                      </div>
                    </div>
                  </div>

                  {currentTabState.selectedFile && (
                    <button
                      className="btn-compact-primary"
                      style={{ alignSelf: 'stretch', justifyContent: 'center', padding: '10px 18px' }}
                      onClick={() =>
                        currentTabState.selectedFile &&
                        executePrediction(
                          currentTabState.selectedFile,
                          currentModality,
                          videoMode,
                          currentTabState.fileSha256
                        )
                      }
                      disabled={currentTabState.isAnalyzing}
                    >
                      <Play size={14} />
                      <span>
                        {currentTabState.isAnalyzing
                          ? 'Running Verification...'
                          : 'Run Verification Scan'}
                      </span>
                    </button>
                  )}
                </div>

                {/* Modality Quick Demo Presets + Collapsible Held-Out Drawer */}
                <div className="tab-samples-col">
                  <div className="card-title-row mb-2">
                    <span className="cyber-mono text-xs text-muted">
                      ONE-CLICK DEMO SAMPLES ({currentModality.toUpperCase()})
                    </span>
                    {activeBankSamples.length > 0 && (
                      <button
                        className="eval-inspect-btn"
                        onClick={() => setShowEvalDrawer((v) => !v)}
                      >
                        {showEvalDrawer ? (
                          <>
                            Hide Held-Out 10R/10F <ChevronUp size={12} style={{ display: 'inline' }} />
                          </>
                        ) : (
                          <>
                            Held-Out Bank ({activeBankSamples.length}){' '}
                            <ChevronDown size={12} style={{ display: 'inline' }} />
                          </>
                        )}
                      </button>
                    )}
                  </div>

                  <div className="demo-inline-grid">
                    {QUICK_DEMOS[currentModality].map((demo) => (
                      <button
                        key={demo.filename}
                        className={`benchmark-chip ${
                          currentTabState.activeSampleName.includes(demo.filename)
                            ? 'active-chip'
                            : ''
                        }`}
                        onClick={() => handleLoadQuickDemo(currentModality, demo)}
                        disabled={currentTabState.isAnalyzing}
                      >
                        <span
                          className={`chip-tag ${
                            demo.tag === 'REAL' ? 'real' : demo.tag === 'AI' ? 'ai' : 'fake'
                          }`}
                        >
                          {demo.tag}
                        </span>
                        <div className="chip-name">{demo.label}</div>
                        <div className="chip-file">{demo.desc}</div>
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              {/* Optional Collapsible 20-Sample Held-Out Picker */}
              {showEvalDrawer && activeBankSamples.length > 0 && (
                <div className="eval-drawer-panel">
                  <div className="card-title-row mb-2">
                    <span className="cyber-mono text-xs text-cyan">
                      HELD-OUT {currentModality.toUpperCase()} SUITE (10 REAL + 10 FAKE)
                    </span>
                    <button
                      className="eval-inspect-btn"
                      onClick={() => {
                        setEvalTab(currentModality);
                        switchTab('evaluation');
                      }}
                    >
                      Open Full Benchmark Matrix →
                    </button>
                  </div>
                  <div className="eval-drawer-grid">
                    {activeBankSamples.map((item) => (
                      <button
                        key={item.id}
                        className={`eval-sample-pill ${
                          currentTabState.activeSampleName.includes(item.filename)
                            ? 'active-sample'
                            : ''
                        }`}
                        onClick={() => handleLoadEvalSample(currentModality, item.filename, true)}
                        disabled={currentTabState.isAnalyzing}
                      >
                        <div className="flex items-center justify-between gap-1">
                          <span
                            className={`chip-tag ${item.ground_truth === 'REAL' ? 'real' : 'fake'}`}
                          >
                            {item.ground_truth}
                          </span>
                          <span className="text-xs text-muted cyber-mono">{item.id}</span>
                        </div>
                        <span className="text-xs text-white truncate">{item.title}</span>
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* FULL-WIDTH PROOF & VISUALIZATION WORKSPACE (100% CONTAINER WIDTH) */}
            {currentTabState.errorMsg && (
              <div className="alert-banner error mt-4">
                <AlertTriangle size={16} />
                <span>{currentTabState.errorMsg}</span>
              </div>
            )}

            {currentTabState.isAnalyzing && (
              <div className="workspace-card fullwidth-status-card mt-4">
                <RefreshCw
                  size={30}
                  className="text-cyan animate-spin"
                  style={{ margin: '0 auto 12px' }}
                />
                <h4 className="text-white font-semibold">Running Multi-Signal Inspection...</h4>
                <p className="text-xs text-muted mt-1">
                  Evaluating authenticity evidence and manipulation indicators across the{' '}
                  {currentModality} channel.
                </p>
              </div>
            )}

            {!currentTabState.isAnalyzing && !result && (
              <div className="workspace-card fullwidth-status-card mt-4">
                <Eye size={34} className="text-cyan" style={{ margin: '0 auto 12px', opacity: 0.7 }} />
                <h4 className="text-white font-semibold">
                  Select a {currentModality} sample above or upload your own file
                </h4>
                <p className="text-xs text-muted mt-2">
                  VeriSight will render full-width technical proof for both Real and Fake signals,
                  explain the final verdict in everyday language, and generate modality visuals
                  below.
                </p>
              </div>
            )}

            {!currentTabState.isAnalyzing && result && resolvedVerdict && (
              <div className="fullwidth-proof-stack mt-4">
                <VerdictBanner
                  verdict={resolvedVerdict}
                  confidence={resolvedConfidence}
                  realProbability={resolvedReal}
                  spoofProbability={resolvedSpoof}
                  modality={currentModality}
                  modelName={MODALITY_CHANNEL_META[currentModality].channelLabel}
                />

                <DualEvidenceSection
                  realEvidence={result.real_evidence}
                  fakeEvidence={result.fake_evidence}
                  technicalExplanation={result.technical_explanation}
                  laymanExplanation={result.layman_explanation}
                  verdictLabel={result.classification_category || resolvedVerdict}
                />

                {currentModality === 'image' && (
                  <ImageForensicView result={result} previewUrl={currentTabState.previewUrl} />
                )}
                {currentModality === 'audio' && (
                  <AudioForensicView result={result} audioUrl={currentTabState.previewUrl} />
                )}
                {currentModality === 'video' && (
                  <VideoForensicView
                    result={result}
                    previewUrl={currentTabState.previewUrl}
                    videoMode={videoMode}
                  />
                )}
                {currentModality === 'fusion' && (
                  <MultimodalFusionView result={result} previewUrl={currentTabState.previewUrl} />
                )}

                <EvidencePanel
                  filename={currentTabState.predictionData!.filename}
                  bytes={currentTabState.selectedFile?.size || 0}
                  sha256={result.sha256 || currentTabState.fileSha256 || 'N/A'}
                  modality={currentModality}
                  verdict={resolvedVerdict}
                  confidence={resolvedConfidence}
                  result={result}
                />
              </div>
            )}
          </section>
        )}

        {/* ================================================================
            TAB 6: 10 REAL VS 10 FAKE BENCHMARK EXPLORER
           ================================================================ */}
        {activeTab === 'evaluation' && (
          <section className="tab-view-panel">
            <div className="tab-header-row">
              <div>
                <div className="section-kicker">
                  <BarChart3 size={13} />
                  <span>HELD-OUT 10 REAL VS 10 FAKE BENCHMARK</span>
                </div>
                <h2 className="section-title">Held-Out Verification Suite Across All 4 Channels</h2>
                <p className="section-desc">
                  80 strictly held-out test samples (10 Real + 10 Fake per modality). Click{' '}
                  <strong>Inspect Live</strong> on any item to open its dedicated tab and view
                  full-width proof.
                </p>
              </div>
              <button
                className="btn-compact-primary"
                onClick={() => handleRunLiveBatch(evalTab)}
                disabled={isRunningBatch}
              >
                <RefreshCw size={15} className={isRunningBatch ? 'animate-spin' : ''} />
                <span>
                  {isRunningBatch
                    ? `Evaluating ${evalTab}...`
                    : `Re-Run Live ${evalTab.toUpperCase()} Batch (20)`}
                </span>
              </button>
            </div>

            {batchError && (
              <div className="alert-banner error mb-3">
                <AlertTriangle size={16} />
                <span>{batchError}</span>
              </div>
            )}

            <div className="eval-summary-metrics">
              {(['image', 'audio', 'video', 'fusion'] as Modality[]).map((mod) => {
                const summary = evalModalitiesSummary[mod];
                const isSelected = evalTab === mod;
                return (
                  <div
                    key={mod}
                    className={`eval-metric-card ${isSelected ? 'active' : ''}`}
                    onClick={() => setEvalTab(mod)}
                    role="button"
                    tabIndex={0}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="cyber-mono text-xs font-bold text-white">
                        {mod.toUpperCase()} (10R + 10F)
                      </span>
                      <span className="badge-micro cyan">
                        {summary ? `${(summary.accuracy * 100).toFixed(1)}% Acc` : '20 Samples'}
                      </span>
                    </div>
                    {summary ? (
                      <div className="text-xs text-muted flex flex-col gap-1">
                        <div>
                          ROC-AUC:{' '}
                          <strong className="text-white">
                            {summary.roc_auc !== null ? summary.roc_auc.toFixed(2) : 'N/A'}
                          </strong>
                        </div>
                        <div className="cyber-mono">
                          TP:{summary.confusion.tp} · TN:{summary.confusion.tn} · FP:
                          {summary.confusion.fp} · FN:{summary.confusion.fn}
                        </div>
                      </div>
                    ) : (
                      <div className="text-xs text-muted">Click Re-Run Batch to compute metrics</div>
                    )}
                  </div>
                );
              })}
            </div>

            <div className="eval-two-col">
              <div className="eval-panel-list">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 size={16} className="text-lime" />
                    <h3 className="card-title">10 Held-Out REAL Samples ({evalTab.toUpperCase()})</h3>
                  </div>
                  <span className="evidence-count-badge badge-real">
                    {realBankSamples.length} clips
                  </span>
                </div>
                {realBankSamples.map((sample) => {
                  const evalRow = activeEvalSummary?.samples?.find((s) => s.id === sample.id);
                  return (
                    <div key={sample.id} className="eval-row-item">
                      <div style={{ minWidth: 0 }}>
                        <div className="text-xs font-semibold text-white truncate">
                          {sample.title}
                        </div>
                        <div className="text-xs text-muted cyber-mono truncate">
                          {sample.source}
                          {evalRow
                            ? ` · Pred: ${evalRow.predicted_verdict} (${(
                                evalRow.fake_score * 100
                              ).toFixed(0)}% risk)`
                            : ''}
                        </div>
                      </div>
                      <button
                        className="eval-inspect-btn"
                        onClick={() => handleLoadEvalSample(evalTab, sample.filename, true)}
                      >
                        <Play size={11} style={{ display: 'inline', marginRight: 4 }} />
                        Inspect Live
                      </button>
                    </div>
                  );
                })}
              </div>

              <div className="eval-panel-list">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <AlertTriangle size={16} className="text-magenta" />
                    <h3 className="card-title">
                      10 Held-Out FAKE / AI Samples ({evalTab.toUpperCase()})
                    </h3>
                  </div>
                  <span className="evidence-count-badge badge-fake">
                    {fakeBankSamples.length} clips
                  </span>
                </div>
                {fakeBankSamples.map((sample) => {
                  const evalRow = activeEvalSummary?.samples?.find((s) => s.id === sample.id);
                  return (
                    <div key={sample.id} className="eval-row-item">
                      <div style={{ minWidth: 0 }}>
                        <div className="text-xs font-semibold text-white truncate">
                          {sample.title}
                        </div>
                        <div className="text-xs text-muted cyber-mono truncate">
                          {sample.source}
                          {evalRow
                            ? ` · Pred: ${evalRow.predicted_verdict} (${(
                                evalRow.fake_score * 100
                              ).toFixed(0)}% risk)`
                            : ''}
                        </div>
                      </div>
                      <button
                        className="eval-inspect-btn"
                        onClick={() => handleLoadEvalSample(evalTab, sample.filename, true)}
                      >
                        <Play size={11} style={{ display: 'inline', marginRight: 4 }} />
                        Inspect Live
                      </button>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="df2024-status-card">
              <div className="flex items-start gap-3">
                <Lock size={18} className="text-magenta" style={{ flexShrink: 0, marginTop: 2 }} />
                <div>
                  <h4 className="text-white font-semibold text-sm">
                    External Benchmark Status:{' '}
                    {systemOverview?.deepfake_eval_2024?.dataset ||
                      'nuriachandra/Deepfake-Eval-2024'}
                  </h4>
                  <p className="text-xs text-muted mt-1">
                    Status:{' '}
                    <strong className="text-white">
                      {systemOverview?.deepfake_eval_2024?.status || 'awaiting_author_approval'}
                    </strong>{' '}
                    —{' '}
                    {systemOverview?.deepfake_eval_2024?.detail ||
                      'Protected by Hugging Face manual author approval (HTTP 403). Evaluation-only runner is ready and adheres strictly to CC-BY-SA-4.0 non-training rules once approved.'}
                  </p>
                </div>
              </div>
            </div>
          </section>
        )}

        {/* ================================================================
            TAB 7: HOW IT WORKS (BACKEND-SERVED DETAILS & CUSTODY LEDGER)
           ================================================================ */}
        {activeTab === 'how-it-works' && (
          <section className="tab-view-panel">
            <div className="tab-header-row">
              <div>
                <div className="section-kicker">
                  <Info size={13} />
                  <span>BACKEND-SERVED ARCHITECTURE &amp; SESSION AUDIT LEDGER</span>
                </div>
                <h2 className="section-title">
                  {systemOverview?.project_title || 'How VeriSight AI Works Under the Hood'}
                </h2>
                <p className="section-desc">
                  {systemOverview?.plain_language_how_it_works ||
                    'All architectural specifications and explanation stages below are served dynamically from the VeriSight backend system overview service.'}
                </p>
              </div>
            </div>

            <div className="pipeline-stages-grid">
              {(systemOverview?.pipeline_stages || []).map((stage, idx) => (
                <div key={idx} className="pipeline-stage-card">
                  <div className="stage-badge-row">
                    <span className="cyber-mono text-xs font-bold text-cyan">
                      STAGE {idx + 1} · {stage.stage.toUpperCase()}
                    </span>
                    <Cpu size={15} className="text-cyan" />
                  </div>

                  <div className="stage-layman-box">
                    <strong className="block text-xs text-cyan mb-1">
                      Plain-English Explanation:
                    </strong>
                    {stage.layman_summary}
                  </div>

                  <div className="stage-technical-box">
                    <strong className="block text-xs text-white mb-1">
                      Backend &amp; Model Details:
                    </strong>
                    {stage.technical_details}
                  </div>
                </div>
              ))}
            </div>

            {history.length > 0 && (
              <div className="eval-panel-list mt-6">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <FileCheck2 size={16} className="text-cyan" />
                    <h3 className="card-title">
                      Current Session Verification Ledger ({history.length})
                    </h3>
                  </div>
                  <Activity size={15} className="text-muted" />
                </div>
                {history.map((item) => (
                  <div key={item.id} className="eval-row-item">
                    <div>
                      <div className="text-xs font-semibold text-white">
                        {item.filename}{' '}
                        <span className="text-muted">({item.modality.toUpperCase()})</span>
                      </div>
                      <div className="text-xs text-muted cyber-mono">
                        {item.timestamp} · {item.verdict} · Risk{' '}
                        {(item.spoofProbability * 100).toFixed(1)}% · SHA256{' '}
                        {item.sha256.slice(0, 14)}...
                      </div>
                    </div>
                    <span
                      className={`verdict-pill-mini ${
                        item.verdict === 'REAL-LIKE'
                          ? 'pill-real'
                          : item.verdict === 'SPOOF-LIKE'
                          ? 'pill-spoof'
                          : 'pill-inconclusive'
                      }`}
                    >
                      {item.verdict}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </section>
        )}

        <footer className="laptop-footer mt-6">
          <div>VeriSight AI · Transparent Dual-Evidence Multimodal Verification</div>
          <div>Local Privacy-First Processing · Chain-of-Custody Audit Ready</div>
        </footer>
      </main>
    </div>
  );
}
