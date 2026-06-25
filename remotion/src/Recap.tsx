import React from "react";
import { AbsoluteFill, Audio, Series, staticFile } from "remotion";
import type { Timeline } from "./timeline";
import { Scene } from "./Scene";

// Props ARE the Timeline (flattened) so a generated timeline_partN.json can be passed
// directly via `--props=...` with no wrapper object.
export const Recap: React.FC<Timeline> = (timeline) => {
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      {timeline.audio ? <Audio src={staticFile(timeline.audio)} /> : null}
      <Series>
        {timeline.scenes.map((s) => (
          <Series.Sequence key={s.id} durationInFrames={s.durationFrames}>
            <Scene
              src={staticFile(s.image)}
              animation={s.animation}
              durationInFrames={s.durationFrames}
            />
          </Series.Sequence>
        ))}
      </Series>
    </AbsoluteFill>
  );
};
