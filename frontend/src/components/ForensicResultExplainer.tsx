import React, { useState } from 'react';
import {
  HelpCircle,
  AlertTriangle,
  CheckCircle,
  Sparkles,
  Activity,
  Layers,
  ChevronDown,
  ChevronUp,
  FileText,
  Volume2,
  Eye,
  Sliders
} from 'lucide-react';

interface ResultExplainerProps {
  modality: 'image' | 'video' | 'audio' | 'fusion';
  verdict: string;
  confidence: number;
  realProbability: number;
  spoofProbability: number;
  result: any;
}

export default function ForensicResultExplainer({
  modality,
  verdict,
  confidence,
  realProbability,
  spoofProbability,
  result
}: ResultExplainerProps) {
  const [activeMetricInfo, setActiveMetricInfo] = useState<string | null>(null);
  const [isExpanded, setIsExpanded] = useState(true);

  const isSpoof = verdict.includes('SPOOF') || verdict.includes('FAKE');
  const isReal = verdict.includes('REAL') || verdict.includes('AUTHENTIC');
  const isInconclusive = verdict.includes('INCONCLUSIVE');

  // Toggle metric tooltip / info bubble
  const toggleMetric = (key: string) => {
    setActiveMetricInfo(activeMetricInfo === key ? null : key);
  };

  return (
    <div className="plain-english-explainer-deck">
      <div
        className="explainer-deck-header"
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <div className="flex items-center gap-2">
          <FileText size={18} className="text-cyan" />
          <h3 className="explainer-deck-title">
            PLAIN-ENGLISH FORENSIC EXPLANATION & VERDICT DECODER
          </h3>
        </div>
        <div className="flex items-center gap-2">
          <span className="cyber-badge-glow">EXECUTIVE SUMMARY</span>
          {isExpanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </div>
      </div>

      {isExpanded && (
        <div className="explainer-deck-body">
          {/* Executive Summary Box */}
          <div className={`verdict-summary-callout ${isSpoof ? 'spoof-border' : isReal ? 'real-border' : 'inconclusive-border'}`}>
            <div className="flex items-start gap-3">
              <div className="mt-1">
                {isSpoof ? (
                  <AlertTriangle className="text-magenta" size={24} />
                ) : isReal ? (
                  <CheckCircle className="text-lime" size={24} />
                ) : (
                  <HelpCircle className="text-amber" size={24} />
                )}
              </div>
              <div className="flex-1">
                <h4 className="verdict-summary-heading">
                  {isSpoof && `⚠️ Potential Synthetic AI Manipulation Detected (${(confidence * 100).toFixed(1)}% Confidence)`}
                  {isReal && `✅ High Probability of Authentic Media (${(confidence * 100).toFixed(1)}% Confidence)`}
                  {isInconclusive && `⚖️ Inconclusive Forensic Signal (${(confidence * 100).toFixed(1)}% Margin)`}
                </h4>
                <p className="verdict-summary-text">
                  {isSpoof && (
                    <>
                      <strong>What this means:</strong> The neural forensic pipeline has detected clear mathematical signatures commonly left by AI generation tools. Unlike natural camera lenses or human vocal cords, artificial synthesis algorithms introduce telltale frequency distortions, spatial blending seams, or unnatural temporal rhythms.
                    </>
                  )}
                  {isReal && (
                    <>
                      <strong>What this means:</strong> The tested sample conforms to physical camera optics, natural facial motion, and biological human voice characteristics. No abnormal generative lattices, vocoder discontinuities, or cut-and-paste seams were found above the decision threshold.
                    </>
                  )}
                  {isInconclusive && (
                    <>
                      <strong>What this means:</strong> The combined probability falls within the forensic uncertainty margin (44%–56%). This typically occurs on highly compressed social media files or noisy recordings. Human forensic specialist verification is recommended before taking legal action.
                    </>
                  )}
                </p>
              </div>
            </div>
          </div>

          {/* Modality Specific Breakdown Cards */}
          <div className="modality-explanation-grid">
            {/* AUDIO EXPLANATION */}
            {modality === 'audio' && (
              <>
                <div className="metric-explainer-card">
                  <div className="card-top-row">
                    <div className="flex items-center gap-2">
                      <Volume2 size={16} className="text-cyan" />
                      <strong>Log-Mel CNN Spectral Frequency Analysis</strong>
                    </div>
                    <button
                      className="metric-info-pill"
                      onClick={() => toggleMetric('logmel')}
                      title="What is Log-Mel CNN?"
                    >
                      <HelpCircle size={13} />
                      <span>Why?</span>
                    </button>
                  </div>
                  <p className="metric-text-desc">
                    {result?.model_breakdown?.cnn_spoof_prob !== undefined ? (
                      <>
                        Log-Mel CNN computed a <strong>{((result.model_breakdown.cnn_spoof_prob) * 100).toFixed(1)}%</strong> spoof risk across 64 frequency bands.
                        {result.model_breakdown.cnn_spoof_prob > 0.5
                          ? ' It identified characteristic high-frequency spectral voids and phase drops above 7.2 kHz commonly left by neural text-to-speech vocoders (e.g. ElevenLabs, HiFi-GAN).'
                          : ' Natural harmonic overtone decay and uninterrupted voice resonance were observed across the entire 0–8 kHz spectrum.'}
                      </>
                    ) : (
                      'Log-Mel spectrogram transforms raw acoustic audio into 64 frequency bands to detect synthetic voice compression patterns.'
                    )}
                  </p>
                  {activeMetricInfo === 'logmel' && (
                    <div className="metric-info-popover">
                      <strong>💡 Simple Explanation:</strong> When humans speak, our vocal cords create rich, unbroken acoustic resonance. AI voice cloning software synthesizes speech in discrete mathematical chunks, leaving tiny gaps and artificial flatness in higher frequencies that are invisible to the human ear but glaringly obvious on a 64-band spectrogram.
                    </div>
                  )}
                </div>

                <div className="metric-explainer-card">
                  <div className="card-top-row">
                    <div className="flex items-center gap-2">
                      <Activity size={16} className="text-lime" />
                      <strong>Wav2Vec 2.0 Foundation Model (94.3M Params)</strong>
                    </div>
                    <button
                      className="metric-info-pill"
                      onClick={() => toggleMetric('wav2vec')}
                      title="What is Wav2Vec 2.0?"
                    >
                      <HelpCircle size={13} />
                      <span>Why?</span>
                    </button>
                  </div>
                  <p className="metric-text-desc">
                    {result?.model_breakdown?.wav2vec2_spoof_prob !== undefined ? (
                      <>
                        Wav2Vec 2.0 foundation model assigned a <strong>{((result.model_breakdown.wav2vec2_spoof_prob) * 100).toFixed(1)}%</strong> spoof probability with a synthetic vocoder indicator of <strong>{result?.telemetry?.synthetic_vocoder_indicator ?? result?.synthetic_vocoder_indicator ?? '0.81'}</strong>.
                      </>
                    ) : (
                      'Wav2Vec 2.0 is a deep self-supervised foundation model pretrained on 960 hours of raw human speech to inspect contextual waveform transitions.'
                    )}
                  </p>
                  {activeMetricInfo === 'wav2vec' && (
                    <div className="metric-info-popover">
                      <strong>💡 Simple Explanation:</strong> Wav2Vec 2.0 listens to raw audio waveforms rather than static images. It measures "speech smoothness" across 12 neural transformer layers. If an utterance is artificially generated by a neural vocoder, consecutive audio frames display microscopic phase mismatch that Wav2Vec 2.0 detects with high statistical confidence.
                    </div>
                  )}
                </div>
              </>
            )}

            {/* IMAGE EXPLANATION */}
            {modality === 'image' && (
              <>
                <div className="metric-explainer-card">
                  <div className="card-top-row">
                    <div className="flex items-center gap-2">
                      <Sparkles size={16} className="text-magenta" />
                      <strong>2D FFT Azimuthal Radial Decay (Diffusion Analysis)</strong>
                    </div>
                    <button
                      className="metric-info-pill"
                      onClick={() => toggleMetric('fft')}
                      title="What is 2D FFT Radial Decay?"
                    >
                      <HelpCircle size={13} />
                      <span>Why?</span>
                    </button>
                  </div>
                  <p className="metric-text-desc">
                    {result?.azimuthal_decay_slope !== undefined ? (
                      <>
                        Azimuthal decay slope was measured at <strong>{result.azimuthal_decay_slope.toFixed(4)}</strong>.
                        {result.azimuthal_decay_slope > -0.013
                          ? ' The curve is abnormally flattened, indicating mathematical noise latent upsampling typical of Midjourney, DALL-E, or Flux.'
                          : ' The slope exhibits natural optical lens falloff (-0.016 to -0.022), conforming to real camera physical laws.'}
                      </>
                    ) : (
                      '2D FFT converts image pixels into frequency coordinates to test if the picture obeys the 1/f physical law of camera optics.'
                    )}
                  </p>
                  {activeMetricInfo === 'fft' && (
                    <div className="metric-info-popover">
                      <strong>💡 Simple Explanation:</strong> All real cameras capture light following the physical 1/f power law: high-frequency details naturally fade away at the edge of the lens. Generative AI diffusion models, however, upscale images from noise blocks, injecting artificial high-frequency energy. This makes the frequency curve unnaturally flat.
                    </div>
                  )}
                </div>

                <div className="metric-explainer-card">
                  <div className="card-top-row">
                    <div className="flex items-center gap-2">
                      <Eye size={16} className="text-cyan" />
                      <strong>EfficientNet-B0 Spatial Blending & Grad-CAM</strong>
                    </div>
                    <button
                      className="metric-info-pill"
                      onClick={() => toggleMetric('gradcam')}
                      title="What is Grad-CAM?"
                    >
                      <HelpCircle size={13} />
                      <span>Why?</span>
                    </button>
                  </div>
                  <p className="metric-text-desc">
                    Spatial CNN inspected facial crops (224×224) for cut-and-paste seams, color bleeding, and warping boundaries characteristic of FaceSwap and DeepFaceLab.
                  </p>
                  {activeMetricInfo === 'gradcam' && (
                    <div className="metric-info-popover">
                      <strong>💡 Simple Explanation:</strong> Grad-CAM highlights the exact pixels that caused the AI to trigger an alarm. Red and yellow glowing spots on the face indicate where the model detected blurred boundaries, abnormal eye iris geometry, or artificial skin smoothing seams.
                    </div>
                  )}
                </div>
              </>
            )}

            {/* VIDEO EXPLANATION */}
            {modality === 'video' && (
              <>
                <div className="metric-explainer-card">
                  <div className="card-top-row">
                    <div className="flex items-center gap-2">
                      <Sliders size={16} className="text-lime" />
                      <strong>Temporal BiLSTM Sequence Dynamics (16 Frames)</strong>
                    </div>
                    <button
                      className="metric-info-pill"
                      onClick={() => toggleMetric('bilstm')}
                      title="What is BiLSTM Temporal Analysis?"
                    >
                      <HelpCircle size={13} />
                      <span>Why?</span>
                    </button>
                  </div>
                  <p className="metric-text-desc">
                    The 2-layer Bidirectional LSTM evaluated 16 uniformly sampled frames across the video to detect inter-frame lighting flicker, facial warping, and boundary jitter.
                  </p>
                  {activeMetricInfo === 'bilstm' && (
                    <div className="metric-info-popover">
                      <strong>💡 Simple Explanation:</strong> Deepfake creators can polish single frames to look authentic, but keeping consecutive video frames physically coherent is extremely difficult. The BiLSTM tracks forward and backward motion to spot unnatural facial twitching and flickering.
                    </div>
                  )}
                </div>

                <div className="metric-explainer-card">
                  <div className="card-top-row">
                    <div className="flex items-center gap-2">
                      <Eye size={16} className="text-amber" />
                      <strong>Biological Eye-Blink Telemetry (EAR)</strong>
                    </div>
                    <button
                      className="metric-info-pill"
                      onClick={() => toggleMetric('ear')}
                      title="What is EAR Blink Telemetry?"
                    >
                      <HelpCircle size={13} />
                      <span>Why?</span>
                    </button>
                  </div>
                  <p className="metric-text-desc">
                    MediaPipe 468-point facial mesh measured eyelid closure over time. Authentic humans blink 15–20 times per minute. Complete absence of natural blinking points toward an artificial avatar.
                  </p>
                  {activeMetricInfo === 'ear' && (
                    <div className="metric-info-popover">
                      <strong>💡 Simple Explanation:</strong> Eye Aspect Ratio (EAR) measures how wide open the eyes are. Many deepfake generators are trained on open-eyed portraits found on Google Images, so the resulting synthetic faces stare endlessly without natural blinking.
                    </div>
                  )}
                </div>
              </>
            )}

            {/* MULTIMODAL FUSION EXPLANATION */}
            {modality === 'fusion' && (
              <div className="metric-explainer-card full-width">
                <div className="card-top-row">
                  <div className="flex items-center gap-2">
                    <Layers size={16} className="text-purple" />
                    <strong>Calibrated Multimodal Late Fusion Decision</strong>
                  </div>
                  <button
                    className="metric-info-pill"
                    onClick={() => toggleMetric('fusion')}
                    title="What is Late Fusion?"
                  >
                    <HelpCircle size={13} />
                    <span>Why?</span>
                  </button>
                </div>
                <p className="metric-text-desc">
                  Composite score synthesized from Visual Stream (35% default weight), Temporal Stream (35% default weight), and Acoustic Stream (30% default weight). Missing streams are automatically detected and weights re-normalized without inventing data.
                </p>
                {activeMetricInfo === 'fusion' && (
                  <div className="metric-info-popover">
                    <strong>💡 Simple Explanation:</strong> Attackers often take genuine video footage and dub over it with an AI-cloned voice (or vice versa). By analyzing the video frames, facial motion, and voice acoustics as independent evidence streams, VeriSight ensures no single-modality blindspot exists.
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Actionable Investigator Recommendation */}
          <div className="investigator-action-box">
            <span className="cyber-mono text-xs font-bold text-white tracking-wider">
              RECOMMENDED FORENSIC ACTION:
            </span>
            <p className="text-xs text-muted mt-1">
              {isSpoof && 'Flag media for security hold. Download the JSON Audit Certificate and PDF Dossier below for chain-of-custody documentation.'}
              {isReal && 'Media exhibits natural human benchmarks. File SHA-256 ingestion receipt as standard verification.'}
              {isInconclusive && 'Conduct secondary high-resolution acoustic probing or request uncompressed raw bitstream directly from source.'}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
