export type Modality = 'image' | 'audio' | 'video' | 'fusion';
export type AudioMetricsResponse = Record<string, any>;

export type Health = {
  status: string;
  service: string;
  model_status: string;
  active_modalities?: string[];
};

export type Model = {
  modality: 'image' | 'video' | 'audio' | 'fusion';
  status: 'trained' | 'not_trained';
  architecture?: string;
  weights_path?: string;
  note: string;
  metrics?: Record<string, any>;
};

export type InspectResult = {
  status: string;
  filename: string;
  bytes: number;
  sha256: string;
  metadata?: Record<string, any>;
  prediction: null;
  message: string;
  upload_id: string;
};

export type ClassificationCategory =
  | 'AUTHENTIC_REAL'
  | 'FACIAL_DEEPFAKE'
  | 'AI_GENERATED'
  | 'INCONCLUSIVE';

export type ForensicReason = {
  signal: string;
  value: string;
  status: 'normal' | 'anomaly' | 'borderline';
  detail: string;
};

export type FrameResult = {
  frame_number: number;
  prediction: string;
  real_probability: number;
  fake_probability: number;
};

export type AudioPredictionResult = {
  verdict: 'REAL-LIKE' | 'SPOOF-LIKE' | 'INCONCLUSIVE';
  classification_category?: ClassificationCategory;
  prediction: 'real' | 'fake' | 'inconclusive';
  risk_level: 'LOW' | 'MODERATE' | 'HIGH';
  spoof_probability: number;
  real_probability: number;
  confidence: number;
  decision_threshold: number;
  sha256: string;
  why_classified?: string;
  forensic_reasons?: ForensicReason[];
  real_evidence?: ForensicReason[];
  fake_evidence?: ForensicReason[];
  technical_explanation?: string;
  layman_explanation?: string;
  metadata: {
    format: string;
    subtype: string;
    channels: number;
    sample_rate: number;
    samples: number;
    duration_seconds: number;
    file_size_bytes: number;
    filename: string;
  };
  acoustic_features: {
    rms: number;
    zero_crossing_rate: number;
    spectral_centroid_approx_hz: number;
    high_band_energy_ratio?: number;
  };
  spectrogram_preview: {
    shape: [number, number];
    data: number[][];
  };
  model: string;
  analysis_method: string;
  device: string;
  warning: string;
  ensemble_weights?: Record<string, number>;
  modality_breakdown?: {
    logmel_cnn?: {
      spoof_probability: number;
      real_probability: number;
      model_threshold: number;
    };
    wav2vec2?: {
      spoof_probability: number;
      real_probability: number;
      verdict: string;
      raw_classifier_spoof: number;
      vocoder_telemetry?: {
        mean_transition_step: number;
        transition_variance: number;
        frame_cosine_smoothness: number;
        synthetic_vocoder_indicator: number;
      };
      latent_frame_count?: number;
      embedding_dimension?: number;
    } | null;
  };
};

export type VideoPredictionResult = {
  prediction: string;
  verdict?: 'REAL-LIKE' | 'SPOOF-LIKE' | 'INCONCLUSIVE';
  classification_category?: ClassificationCategory;
  real_probability: number;
  fake_probability: number;
  confidence?: number;
  temporal_deepfake_probability?: number;
  genai_probability?: number;
  ffpp_fake_probability?: number;
  why_classified?: string;
  forensic_reasons?: ForensicReason[];
  real_evidence?: ForensicReason[];
  fake_evidence?: ForensicReason[];
  technical_explanation?: string;
  layman_explanation?: string;
  model: string;
  analysis_method?: string;
  total_video_frames?: number;
  sampled_frames?: number;
  frames_analyzed?: number;
  device?: string;
  frame_results?: FrameResult[];
};

export type ImagePredictionResult = {
  prediction: string;
  verdict?: 'REAL-LIKE' | 'SPOOF-LIKE' | 'INCONCLUSIVE';
  classification_category?: ClassificationCategory;
  real_probability: number;
  fake_probability: number;
  confidence?: number;
  model: string;
  input_size?: number;
  explanation_method?: string;
  gradcam_overlay?: string;
  artifact_classification?: string;
  why_classified?: string;
  forensic_reasons?: ForensicReason[];
  real_evidence?: ForensicReason[];
  fake_evidence?: ForensicReason[];
  technical_explanation?: string;
  layman_explanation?: string;
  specialist_scores?: {
    ffpp_facial_deepfake: number;
    genai_diffusion: number;
    raw_genai_model?: number | null;
    face_detected: boolean;
  };
  frequency_telemetry?: {
    spectral_ratio: number;
    radial_decay_slope?: number;
    checkerboard_score: number;
    high_freq_energy: number;
    srm_residual_std?: number;
    srm_kurtosis?: number;
    rgb_noise_corr?: number;
    chroma_hf_ratio?: number;
    has_genai_frequency_anomaly?: boolean;
  };
};

export type FusionPredictionResult = {
  verdict: 'REAL-LIKE' | 'SPOOF-LIKE' | 'INCONCLUSIVE';
  classification_category?: ClassificationCategory;
  composite_spoof_probability: number;
  composite_real_probability: number;
  confidence: number;
  sha256: string;
  why_classified?: string;
  forensic_reasons?: ForensicReason[];
  real_evidence?: ForensicReason[];
  fake_evidence?: ForensicReason[];
  technical_explanation?: string;
  layman_explanation?: string;
  effective_weights: Record<string, number>;
  modality_scores: {
    visual_frame: number;
    temporal_sequence: number;
    audio_spoof: number | null;
  };
  sub_analyses: Record<string, any>;
  fusion_method: string;
  model: string;
  warning: string;
};

export type PredictionResponse = {
  status: string;
  filename: string;
  modality: 'image' | 'video' | 'audio' | 'fusion';
  model_type?: string;
  result: ImagePredictionResult & VideoPredictionResult & AudioPredictionResult & FusionPredictionResult;
};

export type EvalBankItem = {
  id: string;
  filename: string;
  modality: 'image' | 'audio' | 'video' | 'fusion';
  ground_truth: 'REAL' | 'FAKE';
  expected_category: string;
  title: string;
  source: string;
  has_audio?: boolean;
  size_bytes: number;
};

export type EvalModalityResult = {
  modality: string;
  total: number;
  real_count: number;
  fake_count: number;
  accuracy: number;
  roc_auc: number | null;
  confusion: { tp: number; tn: number; fp: number; fn: number };
  elapsed_sec: number;
  samples: Array<{
    id: string;
    filename: string;
    title: string;
    source: string;
    ground_truth: 'REAL' | 'FAKE';
    predicted_verdict: string;
    predicted_category: string;
    correct: boolean;
    fake_score: number;
    real_score: number;
    layman_explanation: string;
  }>;
};

export type SystemOverview = {
  project_title: string;
  plain_language_how_it_works: string;
  pipeline_stages: Array<{
    stage: string;
    layman_summary: string;
    technical_details: string;
  }>;
  eval_bank_summary?: {
    generated_at?: string;
    modalities?: Record<string, EvalModalityResult>;
  };
  deepfake_eval_2024?: {
    dataset: string;
    status: string;
    detail?: string;
  };
};

export type AnalysisHistoryItem = {
  id: string;
  timestamp: string;
  filename: string;
  modality: 'image' | 'video' | 'audio' | 'fusion';
  verdict: 'REAL-LIKE' | 'SPOOF-LIKE' | 'INCONCLUSIVE';
  confidence: number;
  spoofProbability: number;
  sha256: string;
  fileSize: number;
  result: any;
};
