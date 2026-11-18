import React, { useRef, useMemo, useState, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Float } from '@react-three/drei';
import * as THREE from 'three';
import { isWebGLAvailable } from '../../utils/webgl';

// 3D Scanning Biometric Facial Wireframe with Sweeping Laser & Eye Landmark Sensors
function ScanningBiometricFaceMesh({ isProcessing = false }: { isProcessing?: boolean }) {
  const headGroupRef = useRef<THREE.Group>(null);
  const scanBeamRef = useRef<THREE.Mesh>(null);
  const leftEyeRef = useRef<THREE.Group>(null);
  const rightEyeRef = useRef<THREE.Group>(null);
  const earSensorsRef = useRef<THREE.Group>(null);

  // Facial Contour Wireframe geometry
  const faceGeometry = useMemo(() => {
    const geo = new THREE.SphereGeometry(1.2, 32, 24);
    const pos = geo.attributes.position;
    // Morph sphere into an anatomical facial egg shape
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i);
      let y = pos.getY(i);
      let z = pos.getZ(i);

      // Chin taper
      if (y < 0) {
        x *= 1.0 + y * 0.25;
        z *= 1.0 + y * 0.15;
      }
      // Forehead width & nose bridge protrusion
      if (y > -0.2 && y < 0.3 && z > 0) {
        z += (0.3 - Math.abs(y)) * 0.4 * Math.max(0, 1 - Math.abs(x) * 3);
      }
      // Eye socket indentations
      if (y > 0.05 && y < 0.35 && Math.abs(x) > 0.25 && Math.abs(x) < 0.65 && z > 0) {
        z -= 0.12;
      }

      pos.setXYZ(i, x, y, z);
    }
    geo.computeVertexNormals();
    return geo;
  }, []);

  // Eye Landmark Points (MediaPipe 468 mesh EAR blink telemetry points)
  const eyePoints = useMemo(() => {
    const pts = [];
    const count = 12;
    for (let i = 0; i < count; i++) {
      const angle = (i / count) * Math.PI * 2;
      pts.push({
        x: Math.cos(angle) * 0.18,
        y: Math.sin(angle) * 0.09,
        z: 0
      });
    }
    return pts;
  }, []);

  useFrame((state, delta) => {
    const speed = isProcessing ? 1.6 : 0.6;
    const t = state.clock.getElapsedTime() * speed;

    if (headGroupRef.current) {
      // Gentle idle yaw & pitch rotation
      headGroupRef.current.rotation.y = Math.sin(t * 0.4) * 0.25;
      headGroupRef.current.rotation.x = Math.sin(t * 0.3) * 0.08;
    }

    // Sweeping holographic forensic laser beam
    if (scanBeamRef.current) {
      const beamY = Math.sin(t * 1.5) * 1.15;
      scanBeamRef.current.position.y = beamY;
      // Pulse beam opacity
      (scanBeamRef.current.material as THREE.MeshBasicMaterial).opacity = 0.35 + Math.cos(t * 3) * 0.15;
    }

    // Eye Iris Blinking & Contraction
    if (leftEyeRef.current && rightEyeRef.current) {
      const blink = Math.sin(t * 1.2);
      const eyeScaleY = blink > 0.88 ? 0.15 : 1.0; // Spontaneous blink animation
      leftEyeRef.current.scale.y = eyeScaleY;
      rightEyeRef.current.scale.y = eyeScaleY;
    }
  });

  const accentColor = isProcessing ? "#ff5733" : "#38bdf8";

  return (
    <group ref={headGroupRef} position={[0, -0.05, 0]}>
      {/* 3D Facial Wireframe Mesh */}
      <mesh geometry={faceGeometry}>
        <meshStandardMaterial
          color="#1e293b"
          emissive={isProcessing ? "#ff5733" : "#0284c7"}
          emissiveIntensity={isProcessing ? 0.35 : 0.15}
          wireframe
          transparent
          opacity={0.55}
          roughness={0.4}
        />
      </mesh>

      {/* Sweeping Laser Scan Plane */}
      <mesh ref={scanBeamRef} position={[0, 0, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[2.5, 2.5]} />
        <meshBasicMaterial
          color={accentColor}
          transparent
          opacity={0.35}
          side={THREE.DoubleSide}
        />
      </mesh>

      {/* Sweeping Laser Ring Highlight */}
      <mesh position={[0, 0, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[1.25, 0.015, 16, 64]} />
        <meshBasicMaterial color={accentColor} transparent opacity={0.6} />
      </mesh>

      {/* LEFT EYE SENSOR: Iris & Biometric Landmark Nodes */}
      <group ref={leftEyeRef} position={[-0.42, 0.22, 1.02]}>
        {/* Iris Core */}
        <mesh>
          <sphereGeometry args={[0.09, 24, 24]} />
          <meshStandardMaterial
            color={accentColor}
            emissive={accentColor}
            emissiveIntensity={0.8}
            roughness={0.2}
          />
        </mesh>
        {/* Pupil Specular */}
        <mesh position={[0, 0, 0.08]}>
          <sphereGeometry args={[0.035, 16, 16]} />
          <meshBasicMaterial color="#ffffff" />
        </mesh>
        {/* Eye Landmark Reticle Ring */}
        {eyePoints.map((p, i) => (
          <mesh key={`le-${i}`} position={[p.x, p.y, p.z]}>
            <sphereGeometry args={[0.012, 8, 8]} />
            <meshBasicMaterial color={accentColor} />
          </mesh>
        ))}
      </group>

      {/* RIGHT EYE SENSOR: Iris & Biometric Landmark Nodes */}
      <group ref={rightEyeRef} position={[0.42, 0.22, 1.02]}>
        {/* Iris Core */}
        <mesh>
          <sphereGeometry args={[0.09, 24, 24]} />
          <meshStandardMaterial
            color={accentColor}
            emissive={accentColor}
            emissiveIntensity={0.8}
            roughness={0.2}
          />
        </mesh>
        {/* Pupil Specular */}
        <mesh position={[0, 0, 0.08]}>
          <sphereGeometry args={[0.035, 16, 16]} />
          <meshBasicMaterial color="#ffffff" />
        </mesh>
        {/* Eye Landmark Reticle Ring */}
        {eyePoints.map((p, i) => (
          <mesh key={`re-${i}`} position={[p.x, p.y, p.z]}>
            <sphereGeometry args={[0.012, 8, 8]} />
            <meshBasicMaterial color={accentColor} />
          </mesh>
        ))}
      </group>

      {/* ACOUSTIC EAR SENSORS: Left & Right Temporal Nodes */}
      <group ref={earSensorsRef}>
        <mesh position={[-1.22, 0.05, 0.05]}>
          <torusGeometry args={[0.12, 0.02, 12, 24]} />
          <meshBasicMaterial color="#818cf8" transparent opacity={0.8} />
        </mesh>
        <mesh position={[1.22, 0.05, 0.05]}>
          <torusGeometry args={[0.12, 0.02, 12, 24]} />
          <meshBasicMaterial color="#818cf8" transparent opacity={0.8} />
        </mesh>
      </group>

      {/* Biometric Mouth / Lip-Sync Tracking Reticle */}
      <group position={[0, -0.48, 0.95]}>
        <mesh scale={[1.8, 0.6, 1]}>
          <torusGeometry args={[0.16, 0.015, 12, 32]} />
          <meshBasicMaterial
            color={isProcessing ? "#ff5733" : "#38bdf8"}
            transparent
            opacity={0.65}
          />
        </mesh>
      </group>
    </group>
  );
}

interface Clean3DVisualizerProps {
  isProcessing?: boolean;
  height?: string;
}

export default function Clean3DVisualizer({ isProcessing = false, height = '200px' }: Clean3DVisualizerProps) {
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
        3D Biometric Scanner Offline
      </div>
    );
  }

  return (
    <div 
      style={{
        height,
        position: 'relative',
        width: '100%',
        borderRadius: '12px',
        overflow: 'hidden',
        background: 'radial-gradient(circle at center, rgba(30, 41, 75, 0.4) 0%, transparent 75%)'
      }}
    >
      <Canvas
        camera={{ position: [0, 0, 3.2], fov: 45 }}
        gl={{ antialias: true, alpha: true }}
      >
        <ambientLight intensity={1.1} />
        <directionalLight position={[4, 6, 5]} intensity={1.6} />
        <pointLight position={[-3, -2, 2]} intensity={1.0} color={isProcessing ? "#ff5733" : "#38bdf8"} />
        <Float speed={1.2} rotationIntensity={0.15} floatIntensity={0.2}>
          <ScanningBiometricFaceMesh isProcessing={isProcessing} />
        </Float>
        <OrbitControls
          enableZoom={false}
          enablePan={false}
          autoRotate={false}
          rotateSpeed={0.5}
        />
      </Canvas>

      {/* High-Tech Overlay Telemetry Labels */}
      <div style={{
        position: 'absolute',
        top: '8px',
        left: '10px',
        display: 'flex',
        alignItems: 'center',
        gap: '6px',
        fontSize: '9px',
        fontFamily: 'var(--font-mono)',
        color: isProcessing ? '#ff5733' : '#38bdf8',
        pointerEvents: 'none',
        background: 'rgba(9, 13, 22, 0.75)',
        padding: '2px 8px',
        borderRadius: '4px',
        border: '1px solid rgba(56, 189, 248, 0.2)'
      }}>
        <span style={{
          width: '5px',
          height: '5px',
          borderRadius: '9999px',
          background: isProcessing ? '#ff5733' : '#38bdf8',
          boxShadow: `0 0 6px ${isProcessing ? '#ff5733' : '#38bdf8'}`
        }} />
        <span>{isProcessing ? 'SCANNING FACIAL MESH...' : 'BIOMETRIC WIREFRAME · LIVE'}</span>
      </div>

      <div style={{
        position: 'absolute',
        bottom: '8px',
        right: '10px',
        fontSize: '8.5px',
        fontFamily: 'var(--font-mono)',
        color: '#64748b',
        pointerEvents: 'none',
        letterSpacing: '0.04em'
      }}>
        EYE EAR RETICLE · DRAG TO ROTATE
      </div>
    </div>
  );
}
