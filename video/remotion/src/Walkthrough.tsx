import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import manifest from './manifest.json';
import {CaptionOverlay, PageRail} from './components/Overlays';
import {PageScene} from './components/PageScene';
import {CloseScene, ContextScene, HeadlineScene, RagScene, TitleScene} from './components/SpecialScenes';
import {DARK, FONT, FPS} from './theme';

type Scene = (typeof manifest.scenes)[number];

const renderScene = (scene: Scene) => {
  switch (scene.number) {
    case 1:
      return <HeadlineScene />;
    case 2:
      return <TitleScene />;
    case 3:
      return <ContextScene />;
    case 15:
      return <RagScene />;
    case 16:
      return <CloseScene />;
    default:
      return <PageScene scene={scene} />;
  }
};

export const Walkthrough: React.FC<{showCaptions?: boolean}> = ({showCaptions = true}) => {
  const frame = useCurrentFrame();
  const time = frame / FPS;
  const current =
    manifest.scenes.find(
      (scene) => frame >= Math.round(scene.start * FPS) && frame < Math.round((scene.start + scene.duration) * FPS),
    ) ?? manifest.scenes[manifest.scenes.length - 1];

  return (
    <AbsoluteFill style={{backgroundColor: DARK, fontFamily: FONT}}>
      <Audio src={staticFile('narration.mp3')} />
      {manifest.scenes.map((scene) => (
        <Sequence
          key={scene.number}
          from={Math.round(scene.start * FPS)}
          durationInFrames={Math.round(scene.duration * FPS)}
        >
          {renderScene(scene)}
        </Sequence>
      ))}
      <PageRail current={current.number} />
      {showCaptions && <CaptionOverlay time={time} />}
    </AbsoluteFill>
  );
};
