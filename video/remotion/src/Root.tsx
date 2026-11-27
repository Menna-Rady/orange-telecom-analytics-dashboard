import React from 'react';
import {Composition} from 'remotion';
import manifest from './manifest.json';
import {FPS} from './theme';
import {Walkthrough} from './Walkthrough';

const durationInFrames = Math.ceil(manifest.totalDuration * FPS);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="Walkthrough"
      component={Walkthrough}
      durationInFrames={durationInFrames}
      fps={FPS}
      width={1920}
      height={1080}
      defaultProps={{showCaptions: true}}
    />
    <Composition
      id="Walkthrough-NoCaptions"
      component={Walkthrough}
      durationInFrames={durationInFrames}
      fps={FPS}
      width={1920}
      height={1080}
      defaultProps={{showCaptions: false}}
    />
  </>
);
