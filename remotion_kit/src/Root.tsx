import React from 'react';
import {Composition} from 'remotion';
import {ComponentGallery, GALLERY_SCENE_FRAMES} from './compositions/ComponentGallery';
import {calculateEpisodeMetadata, EpisodeComposition} from './compositions/EpisodeComposition';
import {SmokeTest10s} from './compositions/SmokeTest10s';
import {FPS} from './styles/theme';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="SmokeTest10s" component={SmokeTest10s} durationInFrames={300} fps={FPS} width={1920} height={1080} />
      <Composition id="ComponentGallery" component={ComponentGallery} durationInFrames={GALLERY_SCENE_FRAMES * 9} fps={FPS} width={1920} height={1080} />
      <Composition
        id="Episode"
        component={EpisodeComposition}
        calculateMetadata={calculateEpisodeMetadata}
        defaultProps={{allowMissing: false, data: null}}
        durationInFrames={1}
        fps={FPS}
        width={1920}
        height={1080}
      />
    </>
  );
};
