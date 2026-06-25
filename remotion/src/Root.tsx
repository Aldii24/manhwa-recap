import React from "react";
import { Composition } from "remotion";
import { Recap } from "./Recap";
import { sampleTimeline } from "./sample-timeline";
import { totalFrames, type Timeline } from "./timeline";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Recap"
      component={Recap}
      defaultProps={sampleTimeline}
      fps={sampleTimeline.fps}
      width={sampleTimeline.width}
      height={sampleTimeline.height}
      durationInFrames={totalFrames(sampleTimeline)}
      calculateMetadata={({ props }) => {
        const t = props;
        return {
          fps: t.fps,
          width: t.width,
          height: t.height,
          durationInFrames: totalFrames(t),
        };
      }}
    />
  );
};
