import React, { useRef, useMemo, useState, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Float } from '@react-three/drei';
import * as THREE from 'three';
import { isWebGLAvailable } from '../../utils/webgl';

function SubtleForensicOrb({ isProcessing }: { isProcessing: boolean }) {
  const meshRef = useRef<THREE.Mesh>(null);
  const wireRef = useRef<THREE.Mesh>(null);
  const pointsRef = useRef<THREE.Points>(null);

  // Subtle floating particles
  const particles = useMemo(() => {
    const coords = [];
    const count = 350;
    for (let i = 0; i < count; i++) {
      const u = Math.random();
      const v = Math.random();
      const theta = u * 2.0 * Math.PI;
      const phi = Math.acos(2.0 * v - 1.0);
      const r = 1.35 + (Math.random() - 0.5) * 0.15;
      coords.push(
        r * Math.sin(phi) * Math.cos(theta),
        r * Math.sin(phi) * Math.sin(theta),
        r * Math.cos(phi)
      );
    }
    return new Float32Array(coords);
  }, []);

  useFrame((_, delta) => {
    const speed = isProcessing ? 0.8 : 0.25;
    if (meshRef.current) {
      meshRef.current.rotation.y += delta * speed * 0.4;
      meshRef.current.rotation.x += delta * speed * 0.2;
    }
    if (wireRef.current) {
      wireRef.current.rotation.y -= delta * speed * 0.3;
      wireRef.current.rotation.z += delta * speed * 0.15;
    }
    if (pointsRef.current) {
      pointsRef.current.rotation.y += delta * speed * 0.15;
    }
  });

  return (
    <group>
      {/* Inner Glowing Core */}
      <mesh ref={meshRef}>
        <icosahedronGeometry args={[0.95, 2]} />
        <meshStandardMaterial
          color={isProcessing ? '#38bdf8' : '#0284c7'}
          emissive={isProcessing ? '#0284c7' : '#0369a1'}
          emissiveIntensity={isProcessing ? 0.7 : 0.3}
          roughness={0.4}
          metalness={0.8}
          wireframe={false}
        />
      </mesh>

      {/* Clean Outer Wireframe Ring/Cage */}
      <mesh ref={wireRef}>
        <icosahedronGeometry args={[1.22, 1]} />
        <meshBasicMaterial
          color={isProcessing ? '#38bdf8' : '#38bdf8'}
          wireframe
          transparent
          opacity={isProcessing ? 0.6 : 0.35}
        />
      </mesh>

      {/* Floating Orbital Points */}
      <points ref={pointsRef}>
        <bufferGeometry>
          <bufferAttribute
            attach="attributes-position"
            args={[particles, 3]}
          />
        </bufferGeometry>
        <pointsMaterial
          size={0.025}
          color={isProcessing ? '#67e8f9' : '#38bdf8'}
          transparent
          opacity={0.65}
        />
      </points>
    </group>
  );
}

interface Clean3DVisualizerProps {
  isProcessing?: boolean;
}

export default function Clean3DVisualizer({ isProcessing = false }: Clean3DVisualizerProps) {
  const [webgl, setWebgl] = useState(true);

  useEffect(() => {
    setWebgl(isWebGLAvailable());
  }, []);

  if (!webgl) {
    return (
      <div className="flex items-center justify-center h-48 bg-slate-900/60 rounded-xl border border-slate-800 text-slate-400 text-xs font-mono">
        Hardware 3D Acceleration Not Available
      </div>
    );
  }

  return (
    <div className="relative w-full h-56 rounded-xl overflow-hidden bg-gradient-to-b from-slate-900/90 to-slate-950 border border-slate-800 flex items-center justify-center shadow-inner">
      <Canvas
        camera={{ position: [0, 0, 3.2], fov: 45 }}
        gl={{ antialias: true, alpha: true }}
        style={{ pointerEvents: 'auto' }}
      >
        <ambientLight intensity={0.8} />
        <pointLight position={[5, 5, 5]} intensity={1.2} />
        <Float speed={1.5} rotationIntensity={0.4} floatIntensity={0.6}>
          <SubtleForensicOrb isProcessing={isProcessing} />
        </Float>
        <OrbitControls
          enableZoom={false}
          enablePan={false}
          autoRotate={false}
          rotateSpeed={0.6}
        />
      </Canvas>

      {/* Overlay Status Badge */}
      <div className="absolute bottom-2.5 left-3 flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-slate-900/80 border border-slate-800/80 text-[11px] font-mono text-slate-400 pointer-events-none">
        <span className={`w-1.5 h-1.5 rounded-full ${isProcessing ? 'bg-cyan-400 animate-ping' : 'bg-emerald-400'}`} />
        <span>{isProcessing ? 'NEURAL COMPUTE ACTIVE' : '3D FORENSIC TELEMETRY ORB'}</span>
      </div>

      <div className="absolute top-2.5 right-3 text-[10px] font-mono text-slate-500 pointer-events-none">
        DRAG TO ROTATE
      </div>
    </div>
  );
}
