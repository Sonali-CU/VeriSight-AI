import React, { useRef, useMemo, useState, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Float } from '@react-three/drei';
import * as THREE from 'three';
import { isWebGLAvailable } from '../../utils/webgl';

function AestheticRingAndNodes({ isProcessing = false }: { isProcessing?: boolean }) {
  const outerRingRef = useRef<THREE.Mesh>(null);
  const innerRingRef = useRef<THREE.Mesh>(null);
  const coreRef = useRef<THREE.Mesh>(null);
  const node1Ref = useRef<THREE.Group>(null);
  const node2Ref = useRef<THREE.Group>(null);
  const pointsRef = useRef<THREE.Points>(null);

  // Subtle ambient micro-particles
  const particles = useMemo(() => {
    const coords = [];
    const count = 180;
    for (let i = 0; i < count; i++) {
      const u = Math.random();
      const v = Math.random();
      const theta = u * 2.0 * Math.PI;
      const phi = Math.acos(2.0 * v - 1.0);
      const r = 1.6 + (Math.random() - 0.5) * 0.3;
      coords.push(
        r * Math.sin(phi) * Math.cos(theta),
        r * Math.sin(phi) * Math.sin(theta),
        r * Math.cos(phi)
      );
    }
    return new Float32Array(coords);
  }, []);

  useFrame((state, delta) => {
    const speed = isProcessing ? 0.9 : 0.3;
    const t = state.clock.getElapsedTime() * speed;

    if (outerRingRef.current) {
      outerRingRef.current.rotation.z = t * 0.2;
      outerRingRef.current.rotation.x = 0.4 + Math.sin(t * 0.1) * 0.05;
    }

    if (innerRingRef.current) {
      innerRingRef.current.rotation.z = -t * 0.25;
    }

    if (coreRef.current) {
      coreRef.current.rotation.y += delta * speed * 0.5;
    }

    if (node1Ref.current) {
      const angle = t * 0.5;
      const r = 1.4;
      node1Ref.current.position.x = Math.cos(angle) * r;
      node1Ref.current.position.y = Math.sin(angle) * r;
      node1Ref.current.position.z = Math.sin(angle * 2) * 0.15;
    }

    if (node2Ref.current) {
      const angle = t * 0.5 + Math.PI;
      const r = 1.4;
      node2Ref.current.position.x = Math.cos(angle) * r;
      node2Ref.current.position.y = Math.sin(angle) * r;
      node2Ref.current.position.z = Math.cos(angle * 2) * 0.15;
    }

    if (pointsRef.current) {
      pointsRef.current.rotation.y += delta * speed * 0.1;
    }
  });

  return (
    <group rotation={[0.35, -0.25, 0]}>
      {/* Outer Smooth Matte Architectural Ring */}
      <mesh ref={outerRingRef}>
        <torusGeometry args={[1.4, 0.14, 24, 80]} />
        <meshStandardMaterial
          color="#2e3558"
          roughness={0.4}
          metalness={0.6}
        />
      </mesh>

      {/* Thin Inner Accent Ring */}
      <mesh ref={innerRingRef}>
        <torusGeometry args={[1.18, 0.012, 16, 64]} />
        <meshBasicMaterial
          color={isProcessing ? "#ff5733" : "#6366f1"}
          transparent
          opacity={0.7}
        />
      </mesh>

      {/* Floating Center Neural Core Orb */}
      <mesh ref={coreRef}>
        <icosahedronGeometry args={[0.42, 2]} />
        <meshStandardMaterial
          color={isProcessing ? "#ff5733" : "#38bdf8"}
          emissive={isProcessing ? "#ff5733" : "#0284c7"}
          emissiveIntensity={isProcessing ? 0.7 : 0.35}
          roughness={0.3}
          metalness={0.8}
        />
      </mesh>

      {/* Orbiting Satellite Node 1 */}
      <group ref={node1Ref}>
        <mesh>
          <sphereGeometry args={[0.14, 24, 24]} />
          <meshStandardMaterial
            color="#ff5733"
            emissive="#ff5733"
            emissiveIntensity={0.6}
            roughness={0.2}
          />
        </mesh>
      </group>

      {/* Orbiting Satellite Node 2 */}
      <group ref={node2Ref}>
        <mesh>
          <sphereGeometry args={[0.11, 24, 24]} />
          <meshStandardMaterial
            color="#38bdf8"
            emissive="#0284c7"
            emissiveIntensity={0.5}
            roughness={0.3}
          />
        </mesh>
      </group>

      {/* Ambient Points Constellation */}
      <points ref={pointsRef}>
        <bufferGeometry>
          <bufferAttribute
            attach="attributes-position"
            args={[particles, 3]}
          />
        </bufferGeometry>
        <pointsMaterial
          size={0.02}
          color="#94a3b8"
          transparent
          opacity={0.4}
        />
      </points>
    </group>
  );
}

interface Clean3DVisualizerProps {
  isProcessing?: boolean;
  height?: string;
}

export default function Clean3DVisualizer({ isProcessing = false, height = '220px' }: Clean3DVisualizerProps) {
  const [webgl, setWebgl] = useState(true);

  useEffect(() => {
    setWebgl(isWebGLAvailable());
  }, []);

  if (!webgl) {
    return (
      <div 
        style={{ height }}
        className="flex items-center justify-center bg-slate-900/30 rounded-xl text-slate-500 text-[10px] font-mono"
      >
        3D Core Standby
      </div>
    );
  }

  return (
    <div 
      style={{
        height,
        position: 'relative',
        width: '100%',
        borderRadius: '14px',
        overflow: 'hidden',
        background: 'radial-gradient(circle at center, rgba(30, 35, 65, 0.4) 0%, transparent 70%)'
      }}
    >
      <Canvas
        camera={{ position: [0, 0, 3.4], fov: 42 }}
        gl={{ antialias: true, alpha: true }}
      >
        <ambientLight intensity={1.1} />
        <directionalLight position={[4, 6, 4]} intensity={1.4} />
        <pointLight position={[-3, -3, 2]} intensity={0.9} color={isProcessing ? "#ff5733" : "#38bdf8"} />
        <Float speed={1.2} rotationIntensity={0.2} floatIntensity={0.25}>
          <AestheticRingAndNodes isProcessing={isProcessing} />
        </Float>
        <OrbitControls
          enableZoom={false}
          enablePan={false}
          autoRotate={false}
          rotateSpeed={0.4}
        />
      </Canvas>

      <div style={{
        position: 'absolute',
        bottom: '8px',
        right: '12px',
        fontSize: '9px',
        fontFamily: 'var(--font-mono)',
        color: '#636c92',
        pointerEvents: 'none',
        letterSpacing: '0.05em'
      }}>
        3D TELEMETRY · DRAG TO ROTATE
      </div>
    </div>
  );
}
