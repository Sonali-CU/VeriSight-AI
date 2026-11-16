import React, { useRef, useMemo, useState, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Float, Text } from '@react-three/drei';
import * as THREE from 'three';
import { isWebGLAvailable } from '../../utils/webgl';

function ArchitecturalForensicRing({ isProcessing = false }: { isProcessing?: boolean }) {
  const ringRef = useRef<THREE.Mesh>(null);
  const nodeRef = useRef<THREE.Group>(null);
  const node2Ref = useRef<THREE.Group>(null);

  useFrame((state, delta) => {
    const speed = isProcessing ? 1.0 : 0.35;
    const t = state.clock.getElapsedTime() * speed;

    if (ringRef.current) {
      ringRef.current.rotation.z = t * 0.15;
    }

    if (nodeRef.current) {
      // Orbit around the ring
      const angle = t * 0.4;
      const radius = 1.45;
      nodeRef.current.position.x = Math.cos(angle) * radius;
      nodeRef.current.position.y = Math.sin(angle) * radius;
      nodeRef.current.position.z = Math.sin(angle * 2) * 0.15;
    }

    if (node2Ref.current) {
      const angle = t * 0.4 + Math.PI;
      const radius = 1.45;
      node2Ref.current.position.x = Math.cos(angle) * radius;
      node2Ref.current.position.y = Math.sin(angle) * radius;
      node2Ref.current.position.z = Math.cos(angle * 2) * 0.15;
    }
  });

  return (
    <group rotation={[0.4, -0.3, 0]}>
      {/* Smooth Architectural Ring / Arc (Matches User's Image 1) */}
      <mesh ref={ringRef}>
        <torusGeometry args={[1.45, 0.22, 32, 100]} />
        <meshStandardMaterial
          color="#cfd4e2"
          roughness={0.35}
          metalness={0.15}
        />
      </mesh>

      {/* Subtle Inner Accent Wire Ring */}
      <mesh>
        <torusGeometry args={[1.22, 0.015, 16, 64]} />
        <meshBasicMaterial color="#ff5733" transparent opacity={0.6} />
      </mesh>

      {/* Orbiting Forensic Node 1 (Matches dark IAM node in Image 1) */}
      <group ref={nodeRef}>
        <mesh>
          <sphereGeometry args={[0.26, 32, 32]} />
          <meshStandardMaterial
            color="#1b1f3b"
            roughness={0.2}
            metalness={0.8}
          />
        </mesh>
        {/* Glow halo */}
        <mesh scale={1.25}>
          <sphereGeometry args={[0.26, 16, 16]} />
          <meshBasicMaterial
            color={isProcessing ? "#ff5733" : "#6366f1"}
            transparent
            opacity={0.3}
          />
        </mesh>
        <Text
          position={[0, 0, 0.3]}
          fontSize={0.11}
          color="#ffffff"
          anchorX="center"
          anchorY="middle"
          font="https://fonts.gstatic.com/s/inter/v13/UcCO3FwrK3iLTeHuS_fvQtMwCp50KnMw2boKoduKmMEVuLyfAZ9hjp-Ek-_EeA.woff"
        >
          {isProcessing ? "AI" : "SCAN"}
        </Text>
      </group>

      {/* Orbiting Forensic Node 2 */}
      <group ref={node2Ref}>
        <mesh>
          <sphereGeometry args={[0.2, 32, 32]} />
          <meshStandardMaterial
            color="#2a3055"
            roughness={0.3}
            metalness={0.7}
          />
        </mesh>
        <Text
          position={[0, 0, 0.24]}
          fontSize={0.09}
          color="#ffffff"
          anchorX="center"
          anchorY="middle"
          font="https://fonts.gstatic.com/s/inter/v13/UcCO3FwrK3iLTeHuS_fvQtMwCp50KnMw2boKoduKmMEVuLyfAZ9hjp-Ek-_EeA.woff"
        >
          FFT
        </Text>
      </group>
    </group>
  );
}

interface Clean3DVisualizerProps {
  isProcessing?: boolean;
  height?: string;
}

export default function Clean3DVisualizer({ isProcessing = false, height = '320px' }: Clean3DVisualizerProps) {
  const [webgl, setWebgl] = useState(true);

  useEffect(() => {
    setWebgl(isWebGLAvailable());
  }, []);

  if (!webgl) {
    return (
      <div 
        style={{ height }}
        className="flex items-center justify-center bg-slate-900/40 rounded-xl border border-slate-800 text-slate-400 text-xs font-mono"
      >
        3D Engine Offline
      </div>
    );
  }

  return (
    <div 
      style={{ height, position: 'relative', width: '100%', borderRadius: '18px', overflow: 'hidden' }}
    >
      <Canvas
        camera={{ position: [0, 0, 3.8], fov: 45 }}
        gl={{ antialias: true, alpha: true }}
      >
        <ambientLight intensity={1.2} />
        <directionalLight position={[5, 8, 5]} intensity={1.5} />
        <pointLight position={[-4, -4, -2]} intensity={0.8} color="#ff5733" />
        <Float speed={1.2} rotationIntensity={0.2} floatIntensity={0.3}>
          <ArchitecturalForensicRing isProcessing={isProcessing} />
        </Float>
        <OrbitControls
          enableZoom={false}
          enablePan={false}
          autoRotate={false}
          rotateSpeed={0.5}
        />
      </Canvas>

      <div style={{
        position: 'absolute',
        bottom: '10px',
        right: '14px',
        fontSize: '10px',
        fontFamily: 'var(--font-mono)',
        color: '#8b95be',
        pointerEvents: 'none'
      }}>
        DRAG TO ORBIT 3D
      </div>
    </div>
  );
}
