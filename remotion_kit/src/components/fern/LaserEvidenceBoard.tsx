import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { CameraRig } from '../../styles/CameraRig';
import { COLORS, FERN_EASING, FONTS } from '../../styles/theme';

export interface EvidenceNode {
  id: string;
  label: string;
  role: string;
  x: number;
  y: number;
}

export interface EvidenceEdge {
  from: string;
  to: string;
  color: 'red' | 'green';
}

export interface LaserEvidenceBoardProps {
  nodes: EvidenceNode[];
  edges: EvidenceEdge[];
  activeNodeId?: string;
}

export const LaserEvidenceBoard: React.FC<LaserEvidenceBoardProps> = ({
  nodes,
  edges,
  activeNodeId,
}) => {
  const frame = useCurrentFrame();
  const beamPct = interpolate(frame, [6, 30], [0, 1], {
    easing: FERN_EASING,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const nodeMap = new Map(nodes.map((n) => [n.id, n]));

  return (
    <CameraRig startScale={1.0} endScale={1.04}>
      <AbsoluteFill style={{ backgroundColor: COLORS.collageBg }}>
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          {edges.map((edge, idx) => {
            const a = nodeMap.get(edge.from);
            const b = nodeMap.get(edge.to);
            if (!a || !b) return null;
            const stroke = edge.color === 'red' ? '#FF2E2E' : '#22C55E';
            return (
              <line
                key={idx}
                x1={a.x}
                y1={a.y}
                x2={a.x + (b.x - a.x) * beamPct}
                y2={a.y + (b.y - a.y) * beamPct}
                stroke={stroke}
                strokeWidth={3.5}
                style={{ filter: `drop-shadow(0 0 10px ${stroke})` }}
              />
            );
          })}
        </svg>

        {nodes.map((node) => {
          const isActive = !activeNodeId || activeNodeId === node.id;
          return (
            <div
              key={node.id}
              style={{
                position: 'absolute',
                left: node.x - 115,
                top: node.y - 70,
                width: 230,
                backgroundColor: '#162127',
                border: `2px solid ${isActive ? COLORS.accentRed : '#334155'}`,
                padding: '18px 16px',
                borderRadius: 4,
                boxShadow: isActive ? '0 0 28px rgba(217,43,43,0.45)' : '0 10px 24px rgba(0,0,0,0.5)',
                transform: `scale(${isActive ? 1.08 : 0.96})`,
                opacity: isActive ? 1 : 0.35,
              }}
            >
              <div style={{ fontFamily: FONTS.display, fontSize: 20, fontWeight: 700, color: COLORS.textPrimary }}>
                {node.label}
              </div>
              <div style={{ fontFamily: FONTS.mono, fontSize: 13, color: COLORS.textMuted, marginTop: 6 }}>
                {node.role}
              </div>
            </div>
          );
        })}
      </AbsoluteFill>
    </CameraRig>
  );
};
