import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import captions from '../captions.json';
import {ORANGE, WHITE} from '../theme';

export const PageRail: React.FC<{current: number}> = ({current}) => {
  if (current < 4 || current > 14) return null;
  const page = current - 3;
  return (
    <div
      style={{
        position: 'absolute',
        top: 18,
        left: 0,
        right: 0,
        display: 'flex',
        justifyContent: 'center',
        gap: 8,
        zIndex: 50,
      }}
    >
      {Array.from({length: 11}, (_, index) => {
        const active = index + 1 === page;
        return (
          <div
            key={index}
            style={{
              width: 34,
              height: 26,
              borderRadius: 4,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: 13,
              fontWeight: active ? 800 : 600,
              color: active ? DARK_TEXT : '#A8A8A8',
              background: active ? ORANGE : 'rgba(255,255,255,0.08)',
              border: `1px solid ${active ? ORANGE : '#3A3A3A'}`,
            }}
          >
            {index + 1}
          </div>
        );
      })}
    </div>
  );
};

const DARK_TEXT = '#1A1A1A';

export const CaptionOverlay: React.FC<{time: number}> = ({time}) => {
  const cue = captions.find((item) => time >= item.start && time < item.end);
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 6], [0, 1], {extrapolateLeft: 'clamp'});
  if (!cue) return null;
  return (
    <AbsoluteFill style={{pointerEvents: 'none', justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 44}}>
      <div
        style={{
          maxWidth: 1500,
          padding: '12px 26px',
          background: 'rgba(20,20,20,0.82)',
          borderTop: `2px solid ${ORANGE}`,
          borderRadius: 4,
          color: WHITE,
          fontSize: 32,
          lineHeight: 1.28,
          textAlign: 'center',
          opacity,
          boxShadow: '0 8px 30px rgba(0,0,0,0.45)',
        }}
      >
        {cue.text}
      </div>
    </AbsoluteFill>
  );
};

export const OrangeWipe: React.FC = () => {
  const frame = useCurrentFrame();
  const x = interpolate(frame, [0, 12], [0, 1920], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  if (frame > 13) return null;
  return (
    <AbsoluteFill style={{background: ORANGE, transform: `translateX(${x}px)`, zIndex: 90}} />
  );
};
