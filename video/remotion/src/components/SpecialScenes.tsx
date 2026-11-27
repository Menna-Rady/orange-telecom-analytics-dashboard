import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {DARK, FONT, GREY, ORANGE, PANEL, WHITE} from '../theme';
import {OrangeWipe} from './Overlays';

const easeOut = (t: number) => 1 - Math.pow(1 - t, 3);

const Shell: React.FC<{children: React.ReactNode; kicker?: string}> = ({children, kicker}) => (
  <AbsoluteFill
    style={{
      backgroundColor: DARK,
      fontFamily: FONT,
      color: WHITE,
      padding: '92px 120px 130px',
      justifyContent: 'center',
    }}
  >
    <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: 5, background: ORANGE}} />
    {kicker && (
      <div style={{position: 'absolute', top: 52, left: 120, color: ORANGE, fontSize: 18, fontWeight: 800, letterSpacing: 3, textTransform: 'uppercase'}}>
        {kicker}
      </div>
    )}
    {children}
    <OrangeWipe />
  </AbsoluteFill>
);

export const HeadlineScene: React.FC = () => {
  const frame = useCurrentFrame();
  const value = interpolate(frame, [4, 80], [0, 42.71], {extrapolateRight: 'clamp', easing: easeOut});
  const bar1 = interpolate(frame, [20, 100], [0, 42.71], {extrapolateRight: 'clamp', easing: easeOut});
  const bar2 = interpolate(frame, [30, 110], [0, 2.83], {extrapolateRight: 'clamp', easing: easeOut});
  return (
    <Shell kicker="The headline">
      <div style={{fontSize: 150, fontWeight: 800, color: ORANGE, lineHeight: 1, fontVariantNumeric: 'tabular-nums'}}>
        {value.toFixed(2)}%
      </div>
      <div style={{fontSize: 42, marginTop: 18}}>month-to-month customers churn</div>
      <div style={{display: 'flex', alignItems: 'center', gap: 20, marginTop: 50}}>
        <div style={{width: 700, height: 26, background: '#2E2E2E', borderRadius: 13, overflow: 'hidden'}}>
          <div style={{width: `${bar1}%`, height: '100%', background: ORANGE}} />
        </div>
        <div style={{fontSize: 24, color: '#C8C8C8'}}>42.71%</div>
      </div>
      <div style={{display: 'flex', alignItems: 'center', gap: 20, marginTop: 16}}>
        <div style={{width: 700, height: 26, background: '#2E2E2E', borderRadius: 13, overflow: 'hidden'}}>
          <div style={{width: `${bar2}%`, minWidth: 6, height: '100%', background: WHITE}} />
        </div>
        <div style={{fontSize: 24, color: '#C8C8C8'}}>2.83% on two-year contracts</div>
      </div>
      <div style={{marginTop: 46, fontSize: 22, color: GREY}}>public data · unofficial portfolio project</div>
    </Shell>
  );
};

export const TitleScene: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 16], [0, 1], {extrapolateLeft: 'clamp'});
  return (
    <Shell>
      <div style={{display: 'flex', alignItems: 'center', gap: 26, opacity}}>
        <div style={{width: 62, height: 62, background: ORANGE, borderRadius: 6}} />
        <div>
          <div style={{fontSize: 64, fontWeight: 800, lineHeight: 1.05}}>Orange Smart Telecom</div>
          <div style={{fontSize: 64, fontWeight: 800, lineHeight: 1.05, color: ORANGE}}>
            &amp; Device Analytics
          </div>
        </div>
      </div>
      <div style={{marginTop: 38, fontSize: 30, color: '#D0D0D0'}}>
        An 11-page Plotly Dash walkthrough
      </div>
      <div style={{marginTop: 14, fontSize: 22, color: GREY}}>
        Unofficial portfolio project · public datasets · not affiliated with Orange
      </div>
    </Shell>
  );
};

const CONTEXT_CARDS = [
  {name: 'Telco Churn', rows: '7,043', note: 'customer rows'},
  {name: 'Telecom Usage', rows: '100,000', note: 'usage rows'},
  {name: 'Smartphones', rows: '980', note: 'catalogue models'},
];

export const ContextScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return (
    <Shell kicker="Context">
      <div style={{fontSize: 52, fontWeight: 800, marginBottom: 44}}>
        Three datasets. Deliberately never joined.
      </div>
      <div style={{display: 'flex', gap: 24}}>
        {CONTEXT_CARDS.map((card, index) => {
          const progress = spring({frame: frame - 8 - index * 10, fps, config: {damping: 18}});
          return (
            <div
              key={card.name}
              style={{
                flex: 1,
                background: PANEL,
                border: `1px solid #3A3A3A`,
                borderTop: `4px solid ${ORANGE}`,
                borderRadius: 8,
                padding: 28,
                transform: `translateY(${(1 - progress) * 40}px)`,
                opacity: progress,
              }}
            >
              <div style={{fontSize: 20, color: '#B8B8B8'}}>{card.name}</div>
              <div style={{fontSize: 56, fontWeight: 800, color: ORANGE, fontVariantNumeric: 'tabular-nums'}}>
                {card.rows}
              </div>
              <div style={{fontSize: 18, color: GREY}}>{card.note}</div>
            </div>
          );
        })}
      </div>
      <div style={{marginTop: 40, fontSize: 28, color: '#D0D0D0'}}>
        Different populations · different grains · different ID spaces
      </div>
      <div style={{marginTop: 8, fontSize: 24, color: ORANGE}}>No honest key. No fabricated link.</div>
    </Shell>
  );
};

const ADD_NODES = [
  'Manual trigger',
  'Google Drive: search files',
  'Download file',
  'Qdrant: insert vectors',
];
const RETRIEVE_NODES = [
  'Telegram trigger',
  'AI Agent · Gemini + OpenRouter',
  'Vector store tool',
  'Telegram: send text',
];

const Node: React.FC<{label: string; index: number; delay: number}> = ({label, index, delay}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const progress = spring({frame: frame - delay - index * 9, fps, config: {damping: 20}});
  return (
    <div
      style={{
        background: PANEL,
        border: `1px solid ${ORANGE}`,
        borderRadius: 6,
        padding: '11px 16px',
        color: WHITE,
        fontSize: 19,
        transform: `translateX(${(1 - progress) * 26}px)`,
        opacity: progress,
      }}
    >
      {label}
    </div>
  );
};

const Connector: React.FC<{delay: number}> = ({delay}) => {
  const frame = useCurrentFrame();
  const grow = interpolate(frame, [delay, delay + 16], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const dot = ((frame - delay) % 48) / 48;
  return (
    <div style={{height: 26, position: 'relative', marginLeft: 18}}>
      <div style={{width: 2, height: '100%', background: ORANGE, transform: `scaleY(${grow})`, transformOrigin: 'top'}} />
      {grow > 0.9 && (
        <div
          style={{
            position: 'absolute',
            left: -3,
            top: `${dot * 100}%`,
            width: 8,
            height: 8,
            borderRadius: '50%',
            background: WHITE,
          }}
        />
      )}
    </div>
  );
};

export const RagScene: React.FC = () => {
  const frame = useCurrentFrame();
  const chatOpacity = interpolate(frame, [112, 130], [0, 1], {extrapolateLeft: 'clamp'});
  return (
    <Shell kicker="RAG in n8n">
      <div style={{fontSize: 48, fontWeight: 800, marginBottom: 28}}>Two workflows, one grounded answer.</div>
      <div style={{display: 'flex', gap: 40}}>
        <div style={{flex: 1}}>
          <div style={{fontSize: 25, fontWeight: 800, color: ORANGE, marginBottom: 14}}>Add Data · manual</div>
          {ADD_NODES.map((node, index) => (
            <React.Fragment key={node}>
              <Node label={node} index={index} delay={6} />
              {index < ADD_NODES.length - 1 && <Connector delay={18 + index * 9} />}
            </React.Fragment>
          ))}
        </div>
        <div style={{flex: 1}}>
          <div style={{fontSize: 25, fontWeight: 800, color: ORANGE, marginBottom: 14}}>Retrieve Data · Telegram</div>
          {RETRIEVE_NODES.map((node, index) => (
            <React.Fragment key={node}>
              <Node label={node} index={index} delay={30} />
              {index < RETRIEVE_NODES.length - 1 && <Connector delay={42 + index * 9} />}
            </React.Fragment>
          ))}
        </div>
      </div>
      <div style={{display: 'flex', gap: 18, marginTop: 34, opacity: chatOpacity}}>
        <div style={{flex: 1, background: '#2A2A2A', borderRadius: 10, padding: 16, fontSize: 18}}>
          <div style={{color: ORANGE, fontWeight: 700, marginBottom: 6}}>You · Telegram</div>
          What did I say about onboarding in the first twelve months?
        </div>
        <div style={{flex: 1, background: PANEL, border: `1px solid ${ORANGE}`, borderRadius: 10, padding: 16, fontSize: 18}}>
          <div style={{color: ORANGE, fontWeight: 700, marginBottom: 6}}>Bot · retrieved from your documents</div>
          From your notes: churn risk is front-loaded. Median churner tenure is ten months, so onboarding gets 30, 90 and 180-day check-ins.
        </div>
      </div>
      <div style={{position: 'absolute', bottom: 96, left: 120, fontSize: 17, color: GREY}}>
        Credentials in the published export are placeholders · no real tokens or folder IDs
      </div>
    </Shell>
  );
};

export const CloseScene: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [16, 40], [0, 1], {extrapolateLeft: 'clamp'});
  return (
    <Shell>
      <div style={{fontSize: 56, fontWeight: 800, marginBottom: 26}}>What I built</div>
      <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px 36px', fontSize: 26, color: '#D8D8D8'}}>
        <div>11 Dash pages</div>
        <div>3 datasets kept separate</div>
        <div>5 computed inferential tests</div>
        <div>1 audited model result</div>
      </div>
      <div style={{marginTop: 34, fontSize: 24, color: ORANGE}}>
        Next: reproducible model training and time-based validation
      </div>
      <div style={{marginTop: 30, opacity, fontSize: 24}}>
        github.com/Menna-Rady/orange-telecom-analytics-dashboard
      </div>
      <div style={{marginTop: 18, fontSize: 22, color: GREY}}>
        Menna Rady · unofficial portfolio project · not affiliated with Orange
      </div>
    </Shell>
  );
};
