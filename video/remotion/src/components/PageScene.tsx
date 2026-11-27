import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {DARK, FONT, ORANGE, WHITE} from '../theme';
import {OrangeWipe} from './Overlays';

type Scene = {
  number: number;
  title: string;
  start: number;
  duration: number;
  spoken: number;
  text: string;
};
type Rect = {left: number; top: number; width: number; height: number};
type Point = {x: number; y: number};

const SLUGS: Record<number, string> = {
  4: 'page01_executive-overview',
  5: 'page02_customer-churn',
  6: 'page03_telecom-usage',
  7: 'page04_smartphones',
  8: 'page05_statistics',
  9: 'page06_calculations',
  10: 'page07_predictive-model',
  11: 'page08_eda',
  12: 'page09_insights',
  13: 'page10_recommendations',
  14: 'page11_defense',
};

const FULL: Rect = {left: 2, top: 4, width: 96, height: 92};
const FOCUS: Record<number, Rect[]> = {
  4: [{left: 1, top: 6, width: 19, height: 88}, {left: 22, top: 10, width: 52, height: 26}],
  5: [{left: 22, top: 12, width: 36, height: 40}, {left: 59, top: 44, width: 36, height: 40}],
  6: [{left: 22, top: 8, width: 30, height: 14}, {left: 59, top: 14, width: 36, height: 42}],
  7: [{left: 22, top: 8, width: 30, height: 14}, {left: 59, top: 12, width: 36, height: 44}],
  8: [FULL, {left: 22, top: 12, width: 74, height: 70}],
  9: [{left: 22, top: 10, width: 74, height: 74}, FULL],
  10: [{left: 22, top: 34, width: 36, height: 44}, {left: 59, top: 34, width: 36, height: 44}],
  11: [{left: 22, top: 8, width: 74, height: 24}, FULL],
  12: [{left: 22, top: 10, width: 74, height: 44}, {left: 22, top: 55, width: 74, height: 36}],
  13: [{left: 22, top: 10, width: 74, height: 78}, FULL],
  14: [{left: 22, top: 10, width: 74, height: 78}, FULL],
};

const CURSOR: Record<number, Point[]> = {
  4: [{x: 10, y: 30}, {x: 42, y: 36}],
  5: [{x: 30, y: 30}, {x: 70, y: 60}],
  6: [{x: 30, y: 12}, {x: 72, y: 34}],
  7: [{x: 30, y: 12}, {x: 70, y: 36}],
  8: [{x: 50, y: 30}, {x: 68, y: 60}],
  9: [{x: 55, y: 25}, {x: 70, y: 65}],
  10: [{x: 40, y: 40}, {x: 72, y: 46}],
  11: [{x: 42, y: 18}, {x: 70, y: 50}],
  12: [{x: 45, y: 28}, {x: 66, y: 68}],
  13: [{x: 45, y: 30}, {x: 68, y: 62}],
  14: [{x: 48, y: 32}, {x: 72, y: 66}],
};

const METRIC: Record<number, {label: string; value: number; decimals: number; suffix?: string}> = {
  4: {label: 'Churn rate', value: 26.54, decimals: 2, suffix: '%'},
  5: {label: 'High-value churn', value: 34.24, decimals: 2, suffix: '%'},
  6: {label: 'Usage churn', value: 49.56, decimals: 2, suffix: '%'},
  7: {label: '5G share', value: 56.02, decimals: 2, suffix: '%'},
  8: {label: 'χ² statistic', value: 1184.6, decimals: 1},
  9: {label: 'M2M / 2-year gap', value: 15.08, decimals: 2, suffix: '×'},
  10: {label: 'AUC', value: 0.844, decimals: 3},
  11: {label: 'Live controls', value: 3, decimals: 0},
  12: {label: 'Traced insights', value: 7, decimals: 0},
  13: {label: 'Prioritised actions', value: 7, decimals: 0},
  14: {label: 'Interview Q&A', value: 10, decimals: 0},
};

const easeOut = (t: number) => 1 - Math.pow(1 - t, 3);

const CountUp: React.FC<{label: string; value: number; decimals: number; suffix?: string}> = ({
  label,
  value,
  decimals,
  suffix = '',
}) => {
  const frame = useCurrentFrame();
  const current = interpolate(frame, [22, 96], [0, value], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: easeOut,
  });
  return (
    <div
      style={{
        position: 'absolute',
        right: 34,
        bottom: 30,
        zIndex: 30,
        background: 'rgba(26,26,26,0.92)',
        border: `1px solid ${ORANGE}`,
        borderLeft: `5px solid ${ORANGE}`,
        borderRadius: 6,
        padding: '10px 18px',
        color: WHITE,
        fontFamily: FONT,
        minWidth: 210,
      }}
    >
      <div style={{fontSize: 15, letterSpacing: 1, color: '#C8C8C8', textTransform: 'uppercase'}}>
        {label}
      </div>
      <div style={{fontSize: 40, fontWeight: 800, color: ORANGE, fontVariantNumeric: 'tabular-nums'}}>
        {current.toFixed(decimals)}{suffix}
      </div>
    </div>
  );
};

const Highlight: React.FC<{rect: Rect; opacity: number}> = ({rect, opacity}) => {
  if (opacity <= 0.001) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: `${rect.left}%`,
        top: `${rect.top}%`,
        width: `${rect.width}%`,
        height: `${rect.height}%`,
        border: `3px solid ${ORANGE}`,
        borderRadius: 6,
        boxShadow: '0 0 0 2000px rgba(0,0,0,0.62)',
        opacity,
        zIndex: 20,
      }}
    />
  );
};

export const PageScene: React.FC<{scene: Scene}> = ({scene}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const slide = interpolate(frame, [0, 14], [-70, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: easeOut,
  });
  const opacity = interpolate(frame, [0, 12], [0, 1], {extrapolateLeft: 'clamp'});
  const scale = interpolate(frame, [12, durationInFrames], [1, 1.045], {
    extrapolateRight: 'clamp',
  });

  const focusStart = Math.round(durationInFrames * 0.24);
  const switchAt = Math.round(durationInFrames * 0.58);
  const rects = FOCUS[scene.number] ?? [FULL, FULL];
  const firstOpacity = interpolate(
    frame,
    [focusStart, focusStart + 12, switchAt - 8, switchAt],
    [0, 1, 1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'},
  );
  const secondOpacity = interpolate(
    frame,
    [switchAt, switchAt + 12, durationInFrames - 18, durationInFrames - 8],
    [0, 1, 1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'},
  );

  const targets = CURSOR[scene.number] ?? [{x: 12, y: 20}, {x: 40, y: 40}];
  const cursorSplit = Math.round(durationInFrames * 0.55);
  const cursorX =
    frame < cursorSplit
      ? interpolate(frame, [8, cursorSplit], [8, targets[0].x], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
          easing: easeOut,
        })
      : interpolate(frame, [cursorSplit, durationInFrames - 12], [targets[0].x, targets[1].x], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
          easing: easeOut,
        });
  const cursorY =
    frame < cursorSplit
      ? interpolate(frame, [8, cursorSplit], [12, targets[0].y], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
          easing: easeOut,
        })
      : interpolate(frame, [cursorSplit, durationInFrames - 12], [targets[0].y, targets[1].y], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
          easing: easeOut,
        });
  const cursorVisible = frame > 6 && frame < durationInFrames - 8;
  const metric = METRIC[scene.number];

  return (
    <AbsoluteFill style={{backgroundColor: DARK, fontFamily: FONT, overflow: 'hidden'}}>
      <div
        style={{
          position: 'absolute',
          left: 80,
          top: 62,
          width: 1760,
          height: 920,
          background: '#0F0F0F',
          border: '1px solid #3A3A3A',
          borderRadius: 10,
          overflow: 'hidden',
          boxShadow: '0 24px 80px rgba(0,0,0,0.55)',
          transform: `translateX(${slide}px)`,
          opacity,
        }}
      >
        <div
          style={{
            height: 34,
            display: 'flex',
            alignItems: 'center',
            gap: 8,
            paddingLeft: 14,
            background: '#202020',
            borderBottom: `2px solid ${ORANGE}`,
          }}
        >
          <span style={{width: 10, height: 10, borderRadius: '50%', background: '#FF605C'}} />
          <span style={{width: 10, height: 10, borderRadius: '50%', background: '#FFBD44'}} />
          <span style={{width: 10, height: 10, borderRadius: '50%', background: '#00CA4E'}} />
          <span style={{marginLeft: 16, color: '#A0A0A0', fontSize: 13}}>
            orange_dashboard · {scene.title}
          </span>
        </div>
        <div style={{position: 'relative', height: 884, overflow: 'hidden'}}>
          <Img
            src={staticFile(`screenshots/${SLUGS[scene.number]}.jpg`)}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'contain',
              transform: `scale(${scale})`,
              transformOrigin: 'center center',
            }}
          />
          <Highlight rect={rects[0]} opacity={firstOpacity} />
          <Highlight rect={rects[1]} opacity={secondOpacity} />
          {cursorVisible && (
            <svg
              width="28"
              height="34"
              viewBox="0 0 28 34"
              style={{
                position: 'absolute',
                left: `${cursorX}%`,
                top: `${cursorY}%`,
                zIndex: 40,
                filter: 'drop-shadow(0 2px 3px rgba(0,0,0,0.7))',
              }}
            >
              <path d="M2 1 L2 27 L9 20 L14 32 L19 30 L14 18 L24 18 Z" fill={WHITE} stroke={DARK} strokeWidth="2" />
            </svg>
          )}
          {metric && <CountUp {...metric} />}
        </div>
      </div>
      <OrangeWipe />
    </AbsoluteFill>
  );
};
