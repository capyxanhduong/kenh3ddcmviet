import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {CameraRig} from '../../styles/CameraRig';
import {COLORS, FERN_EASING, FONTS} from '../../styles/theme';
import type {Frame, Norm, ShotProps} from '../../types';

export type LaserEvidenceBoardProps = {
  nodes: {id: string; label: string; imageSrc: string; x: Norm; y: Norm; blurEyes?: boolean}[];
  links: {from: string; to: string; color: 'red' | 'blue'; startFrame: Frame}[];
  focusNodeId?: string;
  sourceId: string;
};

const LASER = {red: '#D92B2B', blue: '#0066FF'};

export const LaserEvidenceBoard: React.FC<ShotProps<LaserEvidenceBoardProps>> = ({nodes, links, focusNodeId, durationInFrames}) => {
  const frame = useCurrentFrame();
  const focus = nodes.find((n) => n.id === focusNodeId);
  // camera 2.5D lướt về node trọng tâm trong 24 frame
  const glide = interpolate(frame, [0, 24], [0, 1], {easing: FERN_EASING, extrapolateRight: 'clamp'});
  const dx = focus ? (0.5 - focus.x) * 1920 * 0.25 * glide : 0;
  const dy = focus ? (0.5 - focus.y) * 1080 * 0.25 * glide : 0;

  return (
    <CameraRig durationInFrames={durationInFrames}>
      <AbsoluteFill style={{backgroundColor: COLORS.collageBg}}>
        <AbsoluteFill style={{transform: `translate(${dx}px, ${dy}px)`}}>
          <svg width={1920} height={1080} style={{position: 'absolute'}}>
            {links.map((link, i) => {
              const a = nodes.find((n) => n.id === link.from);
              const b = nodes.find((n) => n.id === link.to);
              if (!a || !b || frame < link.startFrame) return null;
              const t = interpolate(frame, [link.startFrame, link.startFrame + 10], [0, 1], {extrapolateRight: 'clamp'});
              const stroke = LASER[link.color];
              return (
                <line key={i} x1={a.x * 1920} y1={a.y * 1080} x2={(a.x + (b.x - a.x) * t) * 1920} y2={(a.y + (b.y - a.y) * t) * 1080} stroke={stroke} strokeWidth={4} style={{filter: `drop-shadow(0 0 10px ${stroke})`}} />
              );
            })}
          </svg>
          {nodes.map((node, i) => {
            const enter = interpolate(frame, [i * 4, i * 4 + 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
            const dim = focusNodeId && focusNodeId !== node.id;
            return (
              <div key={node.id} style={{position: 'absolute', left: node.x * 1920 - 115, top: node.y * 1080 - 130, width: 230, padding: 10, backgroundColor: '#E8E0CF', boxShadow: '0 10px 24px rgba(0,0,0,0.6)', opacity: enter * (dim ? 0.4 : 1), transform: `scale(${1.2 - 0.2 * enter})`}}>
                <div style={{position: 'relative', width: 210, height: 220, backgroundColor: '#3F3F46', overflow: 'hidden'}}>
                  {node.imageSrc ? <Img src={staticFile(node.imageSrc)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : null}
                  {node.blurEyes ? <div style={{position: 'absolute', left: 0, right: 0, top: 62, height: 36, backdropFilter: 'blur(14px)', backgroundColor: 'rgba(0,0,0,0.75)'}} /> : null}
                </div>
                <div style={{fontFamily: FONTS.sans, fontSize: 20, fontWeight: 700, color: '#111111', textAlign: 'center', marginTop: 8}}>{node.label}</div>
              </div>
            );
          })}
        </AbsoluteFill>
      </AbsoluteFill>
    </CameraRig>
  );
};
