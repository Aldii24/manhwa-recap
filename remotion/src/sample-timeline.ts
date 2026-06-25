import type { Timeline } from "./timeline";

/**
 * Default props for Remotion Studio so the project opens and renders with no real content.
 * Assets live in remotion/public/sample/. Real renders pass --props with a generated
 * timeline_partN.json and --public-dir=../content/<title>.
 */
export const sampleTimeline: Timeline = {
  part: 1,
  fps: 30,
  width: 1920,
  height: 1080,
  audio: null,
  scenes: [
    { id: 1, image: "sample/placeholder.svg", startFrame: 0, durationFrames: 150, animation: "panLeft" },
    { id: 2, image: "sample/placeholder.svg", startFrame: 150, durationFrames: 150, animation: "zoomIn" },
    { id: 3, image: "sample/placeholder.svg", startFrame: 300, durationFrames: 300, animation: "diag" },
  ],
};
