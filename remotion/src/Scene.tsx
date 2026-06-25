import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type { Anim } from "./timeline";
import { kenBurns, toCss } from "./kenburns";

export const Scene: React.FC<{
  src: string;
  animation: Anim;
  durationInFrames: number;
}> = ({ src, animation, durationInFrames }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const p = interpolate(frame, [0, Math.max(durationInFrames - 1, 1)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.ease),
  });

  const transform = toCss(kenBurns(animation, p), width, height);

  return (
    <AbsoluteFill style={{ backgroundColor: "black", overflow: "hidden" }}>
      <Img
        src={src}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform,
          willChange: "transform",
        }}
      />
    </AbsoluteFill>
  );
};
