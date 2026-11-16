import React, { useState } from 'react';
import { Globe, Scan, EyeOff, Eye, Sparkles } from 'lucide-react';
import HoloGlobe from './HoloGlobe';
import CyberScanner3D from './CyberScanner3D';

interface AestheticHero3DProps {
  isScanning?: boolean;
}

export default function AestheticHero3D({ isScanning = false }: AestheticHero3DProps) {
  const [active3DView, setActive3DView] = useState<'globe' | 'scanner' | 'minimized'>('globe');

  if (active3DView === 'minimized') {
    return (
      <div className="aesthetic-hero-minimized">
        <button
          className="cyber-btn-outline"
          onClick={() => setActive3DView('globe')}
        >
          <Eye size={15} className="text-cyan" />
          <span>EXPAND 3D FORENSIC HERO</span>
        </button>
      </div>
    );
  }

  return (
    <div className="aesthetic-hero-container">
      {/* Top 3D Control Strip */}
      <div className="aesthetic-hero-header">
        <div className="flex items-center gap-2">
          <Sparkles size={16} className="text-cyan animate-pulse" />
          <span className="cyber-mono text-xs font-bold text-white tracking-wider">
            3D FORENSIC DIAGNOSTIC ENVIRONMENT
          </span>
          <span className="cyber-badge-glow">INTERACTIVE THREE.JS</span>
        </div>

        <div className="hero-toggle-cluster">
          <button
            className={`hero-toggle-btn ${active3DView === 'globe' ? 'active' : ''}`}
            onClick={() => setActive3DView('globe')}
          >
            <Globe size={14} />
            <span>GLOBAL THREAT RADAR</span>
          </button>

          <button
            className={`hero-toggle-btn ${active3DView === 'scanner' ? 'active' : ''}`}
            onClick={() => setActive3DView('scanner')}
          >
            <Scan size={14} />
            <span>NEURAL SCANNER</span>
          </button>

          <button
            className="hero-toggle-btn minimize-btn"
            onClick={() => setActive3DView('minimized')}
            title="Minimize 3D View to focus on media inspection"
          >
            <EyeOff size={14} />
            <span>MINIMIZE</span>
          </button>
        </div>
      </div>

      {/* 3D Canvas Box */}
      <div className="aesthetic-hero-viewport">
        {active3DView === 'globe' && <HoloGlobe />}
        {active3DView === 'scanner' && <CyberScanner3D isScanning={isScanning} />}
      </div>

      {/* Subtle Hint Bar */}
      <div className="aesthetic-hero-footer">
        <span className="cyber-mono text-xs text-muted">
          💡 Click and drag to orbit in 3D · Scroll down to access the Forensic Ingestion & Prediction Deck
        </span>
      </div>
    </div>
  );
}
