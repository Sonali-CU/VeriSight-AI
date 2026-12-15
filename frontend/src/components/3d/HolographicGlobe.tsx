import React, { useRef, useMemo, useState, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Float } from '@react-three/drei';
import * as THREE from 'three';
import { Eye, Volume2, Film, Layers, Activity, ShieldCheck, Zap } from 'lucide-react';
import { isWebGLAvailable } from '../../utils/webgl';

// Convert Lat/Lng to 3D Sphere coordinates
function latLngToVector3(lat: number, lon: number, radius: number): THREE.Vector3 {
  const phi = (90 - lat) * (Math.PI / 180);
  const theta = (lon + 180) * (Math.PI / 180);
  const x = -(radius * Math.sin(phi) * Math.cos(theta));
  const z = radius * Math.sin(phi) * Math.sin(theta);
  const y = radius * Math.cos(phi);
  return new THREE.Vector3(x, y, z);
}

// Global forensic sensor telemetry coordinates
const SENSOR_NODES = [
  { name: 'North America / Node 01', lat: 38.9, lon: -77.0, risk: 'spoof', type: 'Voice Clone Clustered' },
  { name: 'Europe Central / Node 02', lat: 50.1, lon: 8.6, risk: 'clean', type: 'Diffusion Face Verified' },
  { name: 'East Asia / Node 03', lat: 35.6, lon: 139.6, risk: 'spoof', type: 'Biometric Swap Spike' },
  { name: 'UK South / Node 04', lat: 51.5, lon: -0.12, risk: 'clean', type: 'Temporal Continuity' },
  { name: 'Southeast Asia / Node 05', lat: 1.35, lon: 103.8, risk: 'clean', type: 'Acoustic Baseline' },
  { name: 'South Asia / Node 06', lat: 19.0, lon: 72.8, risk: 'spoof', type: 'Speech Lip-Sync Drift' },
  { name: 'South America / Node 07', lat: -23.5, lon: -46.6, risk: 'spoof', type: 'Latent Noise Disparity' },
  { name: 'Oceania / Node 08', lat: -33.8, lon: 151.2, risk: 'clean', type: 'Spectral Decay Norm' },
];

const CONNECTION_ARCS = [
  [0, 1], // NA to EU
  [1, 3], // EU to UK
  [0, 6], // NA to SA
  [1, 5], // EU to SA
  [5, 4], // SA to SEA
  [4, 2], // SEA to EA
  [2, 7], // EA to Oceania
];

function ThreatArc({ start, end, color }: { start: THREE.Vector3; end: THREE.Vector3; color: string }) {
  const curve = useMemo(() => {
    const mid = start.clone().lerp(end, 0.5);
    const distance = start.distanceTo(end);
    mid.normalize().multiplyScalar(2.0 + distance * 0.28);
    return new THREE.QuadraticBezierCurve3(start, mid, end);
  }, [start, end]);

  const points = useMemo(() => curve.getPoints(40), [curve]);
  const lineGeometry = useMemo(() => new THREE.BufferGeometry().setFromPoints(points), [points]);

  return (
    <primitive
      object={
        new THREE.Line(
          lineGeometry,
          new THREE.LineBasicMaterial({
            color: new THREE.Color(color),
            transparent: true,
            opacity: 0.65,
            blending: THREE.AdditiveBlending,
          })
        )
      }
    />
  );
}

function HolographicCoreSphere() {
  const groupRef = useRef<THREE.Group>(null);
  const ring1Ref = useRef<THREE.Mesh>(null);
  const ring2Ref = useRef<THREE.Mesh>(null);
  const ring3Ref = useRef<THREE.Mesh>(null);
  const scanRingRef = useRef<THREE.Mesh>(null);

  // Generate glowing grid surface points for Earth contours
  const { positions, colors } = useMemo(() => {
    const coords: number[] = [];
    const clrs: number[] = [];
    const radius = 2.0;
    const count = 1600;

    const colorViolet = new THREE.Color('#8b5cf6');
    const colorCyan = new THREE.Color('#38bdf8');
    const colorMagenta = new THREE.Color('#ec4899');

    for (let i = 0; i < count; i++) {
      const u = Math.random();
      const v = Math.random();
      const theta = u * 2.0 * Math.PI;
      const phi = Math.acos(2.0 * v - 1.0);
      const r = radius * (0.98 + (Math.random() - 0.5) * 0.04);

      coords.push(
        r * Math.sin(phi) * Math.cos(theta),
        r * Math.sin(phi) * Math.sin(theta),
        r * Math.cos(phi)
      );

      // Color variation across latitude
      const latRatio = (phi / Math.PI);
      const c = latRatio < 0.35 ? colorViolet : latRatio < 0.7 ? colorCyan : colorMagenta;
      clrs.push(c.r, c.g, c.b);
    }
    return {
      positions: new Float32Array(coords),
      colors: new Float32Array(clrs),
    };
  }, []);

  useFrame((state, delta) => {
    if (groupRef.current) {
      groupRef.current.rotation.y += delta * 0.12;
    }
    if (ring1Ref.current) {
      ring1Ref.current.rotation.z += delta * 0.15;
      ring1Ref.current.rotation.x += delta * 0.06;
    }
    if (ring2Ref.current) {
      ring2Ref.current.rotation.y -= delta * 0.18;
      ring2Ref.current.rotation.z += delta * 0.08;
    }
    if (ring3Ref.current) {
      ring3Ref.current.rotation.x -= delta * 0.1;
      ring3Ref.current.rotation.y += delta * 0.05;
    }
    // Scanning pulse moving up and down the sphere
    if (scanRingRef.current) {
      const time = state.clock.getElapsedTime();
      scanRingRef.current.position.y = Math.sin(time * 1.5) * 1.8;
      scanRingRef.current.scale.setScalar(
        Math.cos(Math.asin(Math.max(-0.95, Math.min(0.95, scanRingRef.current.position.y / 2.0)))) * 1.05
      );
    }
  });

  const nodeVectors = useMemo(() => {
    return SENSOR_NODES.map((node) => latLngToVector3(node.lat, node.lon, 2.0));
  }, []);

  return (
    <group ref={groupRef}>
      {/* Translucent Wireframe Core */}
      <mesh>
        <sphereGeometry args={[1.96, 32, 32]} />
        <meshBasicMaterial
          color="#1e1644"
          wireframe
          transparent
          opacity={0.16}
        />
      </mesh>

      {/* Lat/Long Grid Rings */}
      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <ringGeometry args={[1.97, 1.99, 48]} />
        <meshBasicMaterial color="#38bdf8" transparent opacity={0.3} side={THREE.DoubleSide} />
      </mesh>
      <mesh rotation={[0, 0, 0]}>
        <ringGeometry args={[1.97, 1.99, 48]} />
        <meshBasicMaterial color="#8b5cf6" transparent opacity={0.25} side={THREE.DoubleSide} />
      </mesh>

      {/* Neural Point Cloud Surface */}
      <points>
        <bufferGeometry>
          <bufferAttribute attach="attributes-position" args={[positions, 3]} />
          <bufferAttribute attach="attributes-color" args={[colors, 3]} />
        </bufferGeometry>
        <pointsMaterial
          size={0.038}
          vertexColors
          transparent
          opacity={0.8}
          blending={THREE.AdditiveBlending}
        />
      </points>

      {/* Laser Scanning Ring Pulse */}
      <mesh ref={scanRingRef} rotation={[Math.PI / 2, 0, 0]}>
        <ringGeometry args={[1.98, 2.04, 64]} />
        <meshBasicMaterial
          color="#38bdf8"
          transparent
          opacity={0.7}
          side={THREE.DoubleSide}
          blending={THREE.AdditiveBlending}
        />
      </mesh>

      {/* Outer Orbital Rings in Electric Violet & Cyan */}
      <mesh ref={ring1Ref} rotation={[Math.PI / 3, 0.4, 0]}>
        <ringGeometry args={[2.36, 2.39, 64]} />
        <meshBasicMaterial
          color="#8b5cf6"
          transparent
          opacity={0.45}
          side={THREE.DoubleSide}
          blending={THREE.AdditiveBlending}
        />
      </mesh>

      <mesh ref={ring2Ref} rotation={[-Math.PI / 4, 0.8, 0]}>
        <ringGeometry args={[2.58, 2.61, 64]} />
        <meshBasicMaterial
          color="#06b6d4"
          transparent
          opacity={0.4}
          side={THREE.DoubleSide}
          blending={THREE.AdditiveBlending}
        />
      </mesh>

      <mesh ref={ring3Ref} rotation={[0.2, -Math.PI / 3, 0]}>
        <ringGeometry args={[2.76, 2.78, 64]} />
        <meshBasicMaterial
          color="#ec4899"
          transparent
          opacity={0.3}
          side={THREE.DoubleSide}
          blending={THREE.AdditiveBlending}
        />
      </mesh>

      {/* Arcs between sensor nodes */}
      {CONNECTION_ARCS.map(([startIdx, endIdx], i) => (
        <ThreatArc
          key={i}
          start={nodeVectors[startIdx]}
          end={nodeVectors[endIdx]}
          color={i % 2 === 0 ? '#38bdf8' : '#a855f7'}
        />
      ))}

      {/* Active Sensor Nodes on globe */}
      {SENSOR_NODES.map((node, i) => {
        const pos = nodeVectors[i];
        const isSpoof = node.risk === 'spoof';
        const color = isSpoof ? '#ff5733' : '#10b981';
        return (
          <group key={i} position={pos}>
            <mesh>
              <sphereGeometry args={[0.045, 12, 12]} />
              <meshBasicMaterial color={color} />
            </mesh>
            <mesh>
              <ringGeometry args={[0.07, 0.09, 20]} />
              <meshBasicMaterial
                color={color}
                transparent
                opacity={0.65}
                side={THREE.DoubleSide}
              />
            </mesh>
          </group>
        );
      })}
    </group>
  );
}

function GlobeFallback() {
  return (
    <div className="holo-globe-fallback">
      <div className="radar-screen">
        <div className="radar-sweep" />
        <div className="radar-ring ring-1" />
        <div className="radar-ring ring-2" />
        <div className="radar-ring ring-3" />
        {SENSOR_NODES.map((node, i) => (
          <div
            key={i}
            className={`radar-blip ${node.risk === 'spoof' ? 'blip-high' : 'blip-low'}`}
            style={{
              top: `${50 - node.lat * 0.4}%`,
              left: `${50 + node.lon * 0.22}%`,
            }}
            title={`${node.name}: ${node.type}`}
          />
        ))}
      </div>
      <div className="fallback-caption">
        <span>CYBER FORENSIC SENSOR MATRIX · RADAR PROJECTION</span>
      </div>
    </div>
  );
}

interface HolographicGlobeProps {
  onSelectModality?: (modality: 'image' | 'video' | 'audio' | 'fusion') => void;
  onExploreTech?: () => void;
}

export default function HolographicGlobe({ onSelectModality, onExploreTech }: HolographicGlobeProps) {
  const [hasWebGL, setHasWebGL] = useState(true);

  useEffect(() => {
    setHasWebGL(isWebGLAvailable());
  }, []);

  if (!hasWebGL) {
    return <GlobeFallback />;
  }

  return (
    <div className="holographic-centerpiece-container">
      {/* 3D WebGL Canvas */}
      <div className="holographic-canvas-wrap">
        <Canvas
          camera={{ position: [0, 0.3, 5.2], fov: 44 }}
          gl={{ antialias: true, alpha: true, powerPreference: 'default' }}
          style={{ width: '100%', height: '100%', background: 'transparent' }}
        >
          <ambientLight intensity={0.4} />
          <directionalLight position={[4, 5, 5]} color="#ffffff" intensity={0.9} />
          <pointLight position={[-5, -3, -4]} color="#8b5cf6" intensity={0.8} />
          <pointLight position={[5, -2, 3]} color="#38bdf8" intensity={0.6} />

          <Float speed={1.1} rotationIntensity={0.15} floatIntensity={0.25}>
            <HolographicCoreSphere />
          </Float>

          <OrbitControls
            enablePan={false}
            enableZoom={true}
            minDistance={3.8}
            maxDistance={7.0}
            autoRotate={true}
            autoRotateSpeed={0.5}
            dampingFactor={0.05}
          />
        </Canvas>
      </div>

      {/* Floating Forensic Indicators Around the 3D Globe */}
      <div className="floating-hud-overlay">
        {/* Top-Left: Image Forensics */}
        <div
          className="floating-forensic-card pos-top-left"
          onClick={() => onSelectModality?.('image')}
          role="button"
          tabIndex={0}
        >
          <div className="card-indicator-header">
            <span className="indicator-dot dot-cyan" />
            <Eye size={13} className="text-cyan" />
            <span className="indicator-title">IMAGE FORENSICS</span>
          </div>
          <div className="indicator-desc">Spatial Texture &amp; Spectral Decay</div>
          <div className="indicator-meta">
            <span className="badge-micro cyan">95% Eval Bank Acc</span>
            <span className="badge-micro muted">Saliency Ready</span>
          </div>
        </div>

        {/* Top-Right: Audio Forensics */}
        <div
          className="floating-forensic-card pos-top-right"
          onClick={() => onSelectModality?.('audio')}
          role="button"
          tabIndex={0}
        >
          <div className="card-indicator-header">
            <span className="indicator-dot dot-violet" />
            <Volume2 size={13} className="text-violet" />
            <span className="indicator-title">AUDIO FORENSICS</span>
          </div>
          <div className="indicator-desc">Harmonic &amp; Waveform Transitions</div>
          <div className="indicator-meta">
            <span className="badge-micro violet">Spectral + Phase</span>
            <span className="badge-micro muted">Vocoder Probe</span>
          </div>
        </div>

        {/* Bottom-Left: Video Forensics */}
        <div
          className="floating-forensic-card pos-bottom-left"
          onClick={() => onSelectModality?.('video')}
          role="button"
          tabIndex={0}
        >
          <div className="card-indicator-header">
            <span className="indicator-dot dot-magenta" />
            <Film size={13} className="text-magenta" />
            <span className="indicator-title">VIDEO TEMPORAL</span>
          </div>
          <div className="indicator-desc">16-Frame Motion &amp; Eye-Blink Scan</div>
          <div className="indicator-meta">
            <span className="badge-micro magenta">Temporal Drift</span>
            <span className="badge-micro muted">Frame Sampling</span>
          </div>
        </div>

        {/* Bottom-Right: Late Fusion */}
        <div
          className="floating-forensic-card pos-bottom-right"
          onClick={() => onSelectModality?.('fusion')}
          role="button"
          tabIndex={0}
        >
          <div className="card-indicator-header">
            <span className="indicator-dot dot-lime" />
            <Layers size={13} className="text-lime" />
            <span className="indicator-title">MULTIMODAL FUSION</span>
          </div>
          <div className="indicator-desc">Cross-Modal Weighted Decision Engine</div>
          <div className="indicator-meta">
            <span className="badge-micro lime">35% / 35% / 30%</span>
            <span className="badge-micro muted">Inconclusive Margin</span>
          </div>
        </div>

        {/* Bottom Center Hint */}
        <div className="globe-bottom-telemetry">
          <div className="telemetry-pill">
            <Activity size={11} className="text-cyan pulse" />
            <span>ORBIT ACTIVE · DRAG GLOBE TO ROTATE · CLICK ANY SENSOR TO INSPECT</span>
          </div>
        </div>
      </div>
    </div>
  );
}
